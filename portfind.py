#!/usr/bin/env python3
"""portfind - see which com port belongs to which device.

When a dozen COM entries pile up (virtual ports, bluetooth, old drivers)
it gets hard to tell which one is the board you just plugged in.

No third party dependencies. Windows only (uses the registry and WMI).
"""

import argparse
import json
import re
import subprocess
import sys

try:
    import winreg
except ImportError:
    winreg = None


def serial_registry():
    """Return {port: device_path} from HKLM\\HARDWARE\\DEVICEMAP\\SERIALCOMM.

    Values there map device paths to port names, e.g.
    name='\\DEVICE\\VCP0' data='COM4'. Some builds store it the other
    way around, so check both sides.
    """
    out = {}
    if winreg is None:
        return out
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                             r"HARDWARE\DEVICEMAP\SERIALCOMM")
    except OSError:
        return out
    i = 0
    while True:
        try:
            name, value, _ = winreg.EnumValue(key, i)
        except OSError:
            break
        if re.fullmatch(r"COM\d+", name.upper()):
            port, path = name.upper(), value
        elif re.fullmatch(r"COM\d+", value.upper()):
            port, path = value.upper(), name
        else:
            i += 1
            continue
        out[port] = path
        i += 1
    return out


def friendly_names():
    """Return {port: device description} using one WMI query.

    Win32_PnPEntity names carry the com port in parentheses, e.g.
    'USB-SERIAL CH340 (COM4)'.
    """
    # force utf8 so device names with non-ascii characters survive
    ps = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
          "Get-CimInstance Win32_PnPEntity | ForEach-Object { "
          "if ($_.Name -match '\\((COM\\d+)\\)$') { "
          "\"$($matches[1])`t$($_.Name)\" } }")
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return {}
    names = {}
    for line in p.stdout.splitlines():
        parts = line.split("\t", 1)
        if len(parts) == 2:
            names[parts[0].upper().strip()] = parts[1].strip()
    return names


def scan():
    """Merge registry and WMI data into one sorted list."""
    registry = serial_registry()
    names = friendly_names()
    ports = sorted(set(registry) | set(names))
    rows = []
    for port in ports:
        name = names.get(port, "")
        # drop the redundant "(COMx)" suffix for display
        display = re.sub(r"\s*\(COM\d+\)$", "", name)
        rows.append({
            "port": port,
            "device": display or registry.get(port, "?"),
            "path": registry.get(port, ""),
        })
    return rows


def port_number(port):
    m = re.search(r"\d+", port)
    return int(m.group()) if m else 0


def sort_rows(rows):
    rows.sort(key=lambda r: port_number(r["port"]))
    return rows


def list_all(rows):
    if not rows:
        print("No active COM ports found.")
        return
    print("Active COM ports:\n")
    print("  {:<7} {}".format("PORT", "DEVICE"))
    print("  {:<7} {}".format("----", "-" * 40))
    for r in rows:
        print("  {:<7} {}".format(r["port"], r["device"]))


def show_search(rows, term):
    t = term.lower()
    matches = [r for r in rows
               if t in r["port"].lower() or t in r["device"].lower()]
    if not matches:
        print("No COM port matches '{}'.".format(term))
        return
    for r in matches:
        print("{}  {}".format(r["port"], r["device"]))


def main():
    parser = argparse.ArgumentParser(
        prog="portfind",
        description="See which com port belongs to which device.",
    )
    parser.add_argument("term", nargs="?",
                        help="only show ports/devices matching this text")
    parser.add_argument("--json", action="store_true",
                        help="print machine readable JSON output")
    args = parser.parse_args()

    if winreg is None:
        print("portfind is Windows only (it reads the Windows registry).",
              file=sys.stderr)
        sys.exit(1)

    # keep non-ascii device names readable when piping to tools
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    rows = sort_rows(scan())

    if args.json:
        print(json.dumps({"ports": rows}, indent=2))
        return
    if args.term:
        show_search(rows, args.term)
        return
    list_all(rows)


if __name__ == "__main__":
    main()