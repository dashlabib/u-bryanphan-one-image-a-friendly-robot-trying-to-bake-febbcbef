#!/usr/bin/env python3
"""Copy the robot-baker entry.png to /output/entry.png and verify it."""

import os
import shutil
import struct
import sys

def dimensions(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        if len(data) < 24:
            raise ValueError("truncated PNG")
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if data.startswith(b"\xff\xd8"):
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                raise ValueError("invalid JPEG marker")
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            length = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + length
        raise ValueError("JPEG dimensions not found")
    raise ValueError("unsupported image signature (expected PNG or JPEG)")

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) > 1024 * 1024:
        print(f"entry.png too large: {len(data)} bytes > 1 MiB", file=sys.stderr)
        return 1
    try:
        w, h = dimensions(data)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 1
    if (w, h) != (1024, 1024):
        print(f"entry.png dimensions {w}x{h}, expected 1024x1024", file=sys.stderr)
        return 1
    dest = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        shutil.copyfile(src, dest)
    except OSError:
        dest = os.path.join(os.getcwd(), "out-entry.png")
        shutil.copyfile(src, dest)
    print(f"OK {w}x{h} {len(data)} bytes -> {dest}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
