"""Offline release checks for metadata, icons and the project license."""

import configparser
import hashlib
from pathlib import Path
import struct
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "TA-kerio"


class DistributionTests(unittest.TestCase):
    def test_metadata(self):
        conf = configparser.ConfigParser(interpolation=None)
        conf.read(APP / "default/app.conf", encoding="utf-8")
        self.assertEqual(conf["package"]["id"], APP.name)
        self.assertFalse(conf.getboolean("ui", "is_visible"))
        self.assertFalse(conf.getboolean("install", "is_configured"))
        self.assertTrue(conf["ui"]["label"].strip())
        self.assertTrue(conf["launcher"]["author"].strip())
        self.assertTrue(0 < len(conf["launcher"]["description"]) <= 200)
        version = conf["launcher"]["version"]
        self.assertEqual(conf["id"]["name"], APP.name)
        self.assertEqual(conf["id"]["version"], version)
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn("## " + version + "\n", (ROOT / "CHANGELOG.md").read_text("utf-8"))
        self.assertIn(f"TA-kerio-{version}.tar.gz", (ROOT / "README.md").read_text("utf-8"))

    def test_icons(self):
        for name, pixels in [("appIcon.png", 36), ("appIcon_2x.png", 72)]:
            with self.subTest(name=name):
                data = (APP / "static" / name).read_bytes()
                self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(data[12:16], b"IHDR")
                self.assertEqual(struct.unpack(">II", data[16:24]), (pixels, pixels))
                offset = 8
                parts = []
                while offset < len(data):
                    size, kind = struct.unpack_from(">I4s", data, offset)
                    end = offset + size + 8
                    self.assertEqual(zlib.crc32(data[offset + 4:end]),
                                     struct.unpack_from(">I", data, end)[0])
                    if kind == b"IDAT":
                        parts.append(data[offset + 8:end])
                    offset = end + 4
                self.assertEqual(kind, b"IEND")
                self.assertTrue(zlib.decompress(b"".join(parts)))

    def test_license(self):
        license_bytes = (ROOT / "LICENSE").read_bytes()
        self.assertEqual(hashlib.sha256(license_bytes).hexdigest(),
                         "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30")
        self.assertIn("Apache-2.0", (ROOT / "README.md").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
