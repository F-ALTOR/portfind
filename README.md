# portfind

"Which COM port is it this time?" — when you have bluetooth modems,
virtual ports and old drivers lying around, the com list gets long and
none of the entries say what they are. portfind shows every active COM
port with the device name Windows already knows, so you can pick the
right one without opening device manager.

No dependencies. Single file. **Windows only** (it reads the registry
and asks WMI for the device names).

## usage

    python portfind.py            # list all active com ports
    python portfind.py ch340      # only ports/devices matching "ch340"
    python portfind.py --json     # json output for scripts

example:

    > python portfind.py
    Active COM ports:

      PORT    DEVICE
      ----    ----------------------------------------
      COM1    İletişim Bağlantı Noktası
      COM5    Bluetooth bağlantısı üzerinden Standart Seri
      COM6    Bluetooth bağlantısı üzerinden Standart Seri

    > python portfind.py bluetooth
    COM5  Bluetooth bağlantısı üzerinden Standart Seri
    COM6  Bluetooth bağlantısı üzerinden Standart Seri

USB serial adapters usually show up with names like
"USB-SERIAL CH340 (COM4)", "Silicon Labs CP210x (COM3)" or
"USB Serial Port (FT232R)"; bluetooth and virtual ports are easy to
recognise and skip.

## how it works

- the list of active ports comes from
  `HKLM\HARDWARE\DEVICEMAP\SERIALCOMM` (fast, no permissions needed).
- the friendly names come from one `Win32_PnPEntity` query; the port
  number is in the parentheses of the device name.
- if the WMI query fails for any reason the port list is still shown,
  just without names.

## license

MIT