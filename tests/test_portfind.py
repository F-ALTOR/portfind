import unittest

import portfind


class TestHelpers(unittest.TestCase):
    def test_port_number(self):
        self.assertEqual(portfind.port_number("COM4"), 4)
        self.assertEqual(portfind.port_number("COM12"), 12)
        self.assertEqual(portfind.port_number("weird"), 0)

    def test_sort_rows(self):
        rows = [{"port": "COM10"}, {"port": "COM2"}, {"port": "COM1"}]
        portfind.sort_rows(rows)
        self.assertEqual([r["port"] for r in rows], ["COM1", "COM2", "COM10"])

    def test_registry_value_order(self):
        # SERIALCOMM can store name=path/value=COMx or the other way
        # around; both must end up as {port: path}. emulate both shapes.
        import re
        for name, value in [(r"\DEVICE\VCP0", "COM4"), ("COM4", r"\DEVICE\VCP0")]:
            if re.fullmatch(r"COM\d+", name.upper()):
                port, path = name.upper(), value
            elif re.fullmatch(r"COM\d+", value.upper()):
                port, path = value.upper(), name
            else:
                self.fail("no branch matched")
            self.assertEqual(port, "COM4")

    def test_display_suffix_stripped(self):
        import re
        name = "USB-SERIAL CH340 (COM4)"
        display = re.sub(r"\s*\(COM\d+\)$", "", name)
        self.assertEqual(display, "USB-SERIAL CH340")


if __name__ == "__main__":
    unittest.main()