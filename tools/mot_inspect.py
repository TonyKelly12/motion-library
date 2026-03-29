"""Inspect `.mot` binary clips: header and sample frames (Phase 3)."""

from __future__ import annotations

import argparse
import struct
from pathlib import Path

MOT1_MAGIC = 0x4D4F5431
HEADER_FORMAT = "<IBHB16s"  # magic, servo_count, frame_count (uint16), fps, name[16]
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)


def main() -> None:
    p = argparse.ArgumentParser(description="Inspect a .mot clip (header + first frames).")
    p.add_argument("mot", type=Path, help="Path to .mot file")
    p.add_argument("--frames", type=int, default=10, help="Number of frames to dump")
    args = p.parse_args()
    path = args.mot
    if not path.is_file():
        print(f"mot_inspect: file not found: {path}")
        raise SystemExit(1)
    raw = path.read_bytes()
    if len(raw) < HEADER_SIZE:
        print(f"mot_inspect: file too short ({len(raw)} bytes, need >= {HEADER_SIZE})")
        raise SystemExit(1)
    magic, servo_count, frame_count, fps, name_bytes = struct.unpack_from(
        HEADER_FORMAT, raw, 0
    )
    name = name_bytes.split(b"\x00", 1)[0].decode("ascii", errors="replace")
    print(f"Magic: 0x{magic:08X} (expected MOT1 0x{MOT1_MAGIC:08X})")
    print(f"Servo count: {servo_count}")
    print(f"Frame count: {frame_count}")
    print(f"FPS: {fps}")
    print(f"Name: {name!r}")
    expected = HEADER_SIZE + servo_count * frame_count
    print(f"Expected size: {expected} bytes, actual: {len(raw)} bytes")
    if len(raw) != expected:
        print("Warning: size mismatch — file may be corrupt or format differs.")
    payload = raw[HEADER_SIZE:]
    n_show = min(max(args.frames, 0), frame_count)
    for f in range(n_show):
        row = payload[f * servo_count : (f + 1) * servo_count]
        vals = list(row)
        print(f"  frame {f}: {vals}")


if __name__ == "__main__":
    main()
