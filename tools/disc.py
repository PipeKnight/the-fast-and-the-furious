"""Identify a The Fast and the Furious (PS2, 2006) image and extract its boot program."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys


SECTOR = 2048
# Boot serials seen so far. Other editions are added after a real image has been examined.
EDITIONS = {"SLUS_214.49": "--ntsc"}


class Iso:
    def __init__(self, path):
        self.file = open(path, "rb")
        self.length = Path(path).stat().st_size
        pvd = self.read(16, SECTOR)
        if pvd[:6] != b"\x01CD001":
            raise ValueError("Not a plain 2048-byte-sector ISO 9660 image")
        self.volume = pvd[40:72].decode("ascii", "replace").strip()
        self.sectors = struct.unpack_from("<I", pvd, 80)[0]
        self.dates = pvd[813:830].decode("ascii", "replace")
        self.files = {}
        self.walk(*struct.unpack_from("<I4xI", pvd, 158), "", set())

    def read(self, sector, size):
        self.file.seek(sector * SECTOR)
        data = self.file.read(size)
        if len(data) != size:
            raise ValueError(f"Truncated image at sector {sector}")
        return data

    def walk(self, sector, size, prefix, seen):
        if sector in seen or size > 4 << 20:
            raise ValueError("Invalid directory tree")
        seen.add(sector)
        data = self.read(sector, size)
        at = 0
        while at < size:
            length = data[at]
            if not length:
                at = (at // SECTOR + 1) * SECTOR
                continue
            extent, bytes_ = struct.unpack_from("<I4xI", data, at + 2)
            name = data[at + 33:at + 33 + data[at + 32]]
            if name not in (b"\0", b"\1"):
                path = prefix + name.decode("ascii", "replace").split(";")[0]
                if data[at + 25] & 2:
                    self.walk(extent, bytes_, path + "/", seen)
                else:
                    self.files[path.upper()] = (extent, bytes_)
            at += length

    def get(self, name):
        return self.read(*self.files[name.upper()])


def boot_program(iso):
    config = iso.get("SYSTEM.CNF").decode("ascii", "replace")
    match = re.search(r"BOOT2\s*=\s*cdrom0:\\+([^;\s]+)", config, re.I)
    if not match:
        raise ValueError("SYSTEM.CNF has no BOOT2 entry")
    return match[1].replace("\\", "/").upper(), config


def check_elf(data):
    if data[:7] != b"\x7fELF\1\1\1" or struct.unpack_from("<HH", data, 16) != (2, 8):
        raise ValueError("The boot program is not a little-endian MIPS executable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--extract", type=Path, help="write the boot program and dependency hashes here")
    parser.add_argument("--list", action="store_true", help="print every file with its size")
    args = parser.parse_args()
    iso = Iso(args.image)
    name, config = boot_program(iso)
    program = iso.get(name)
    check_elf(program)
    print(" | ".join(config.split("\r\n")).strip(" |"))
    print(f"volume {iso.volume!r}, created {iso.dates}, {iso.sectors} sectors declared, "
          f"{iso.length // SECTOR} in the image, {len(iso.files)} files")
    print(f"{name}: {len(program)} bytes, SHA-256 {hashlib.sha256(program).hexdigest()}")
    past = [n for n, (s, b) in iso.files.items() if s * SECTOR + b > iso.length]
    empty = [n for n, (s, b) in iso.files.items() if not b]
    print(f"files past the end: {past or 'none'}; empty files: {empty or 'none'}")
    if args.list:
        for path, (sector, size) in sorted(iso.files.items(), key=lambda e: e[1]):
            print(f"{sector:8} {size:11} {path}")
    if args.extract:
        if name not in EDITIONS:
            raise ValueError(f"Unsupported edition: {name}")
        args.extract.mkdir(parents=True, exist_ok=True)
        modules = {n: hashlib.sha256(iso.get(n)).hexdigest()
                   for n in sorted(iso.files) if n.endswith((".IRX", ".IMG", ".ELF"))}
        (args.extract / name).write_bytes(program)
        (args.extract / "dependencies.json").write_text(json.dumps(modules, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        sys.exit(f"disc: {error}")
