"""The pictures of tests/card_look.py, without a game."""
import argparse
import datetime
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_look  # noqa: E402

FORM = r"""Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$f = New-Object Windows.Forms.Form -Property @{ClientSize = '320,200'; BackColor = [Drawing.Color]::FromArgb(200, 100, 50); StartPosition = 'CenterScreen'}
[Windows.Forms.Application]::Run($f)"""


def read_png(path):
    data, at, body = path.read_bytes(), 8, b""
    width, height = struct.unpack(">II", data[16:24])
    while at < len(data):
        size, name = struct.unpack(">I4s", data[at:at + 8])
        assert struct.unpack(">I", data[at + 8 + size:at + 12 + size])[0] == zlib.crc32(data[at + 4:at + 8 + size])
        body += data[at + 8:at + 8 + size] if name == b"IDAT" else b""
        at += 12 + size
    raw = zlib.decompress(body)
    return width, height, b"".join(raw[y * (width * 3 + 1) + 1:(y + 1) * (width * 3 + 1)] for y in range(height))


class Pictures(unittest.TestCase):
    def test_colours_and_size(self):
        rgb = card_look.channels(2, 1, bytes([3, 2, 1, 0, 6, 5, 4, 0]), 4, (2, 1, 0))
        self.assertEqual(rgb, bytes([1, 2, 3, 4, 5, 6]))
        four = bytes(x for pixel in range(8) for x in (pixel, 10 + pixel, 20 + pixel))  # 4 x 2
        self.assertEqual(card_look.small(4, 2, four, 2), (2, 1, bytes([0, 10, 20, 2, 12, 22])))

    def test_sheet(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sheet.png"
            card_look.sheet(path, [])
            self.assertFalse(path.exists())
            card_look.sheet(path, [(2, 2, bytes([9] * 12)), (1, 1, bytes([7] * 3)), (2, 2, bytes([5] * 12))], across=2)
            width, height, rgb = read_png(path)
            self.assertEqual((width, height, len(rgb)), (12, 6, 12 * 6 * 3))
            self.assertEqual((rgb[0], rgb[6 * 3], rgb[12 * 3 * 3], rgb[2 * 3]), (9, 7, 5, 255))

    def test_end(self):
        now = datetime.datetime(2027, 1, 3, 10, 30, 15)
        self.assertEqual(card_look.seconds_until("10:54", now), 23 * 60 + 45)
        self.assertLess(card_look.seconds_until("10:30", now), 0)
        here = Path(__file__).resolve().parent
        plenty = argparse.Namespace(data=here / "not there", end=time.monotonic() + 60, free_gb=0)
        self.assertIsNone(card_look.reason_to_stop(plenty))
        plenty.free_gb = 10 ** 9
        self.assertIn("GB are free", card_look.reason_to_stop(plenty))
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) as part, card_look.guarded(plenty, part) as why:
            self.assertNotEqual(part.wait(20), 0)
        self.assertIn("GB are free", why[0])

    @unittest.skipUnless(os.name == "nt" and os.environ.get("GITHUB_ACTIONS"), "opens a window")
    def test_window(self):
        with subprocess.Popen(["powershell", "-NoProfile", "-Command", FORM], stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW) as form:
            try:
                picture, end = None, time.monotonic() + 60
                while time.monotonic() < end and (not picture or picture[2][:3] != bytes([200, 100, 50])):
                    time.sleep(0.5)
                    picture = card_look.window_picture(form.pid)
            finally:
                form.kill()
        self.assertIsNotNone(picture)
        self.assertEqual((picture[:2], picture[2]), ((320, 200), bytes([200, 100, 50]) * 320 * 200))


if __name__ == "__main__":
    unittest.main()
