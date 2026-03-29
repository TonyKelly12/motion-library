"""Pack retargeted uint8 servo frames into `.mot` binary files (Phase 3)."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="Pack numpy servo data into a .mot file (Phase 3).")
    p.add_argument("--input", type=Path, help="Numpy .npy or similar (stub)")
    p.add_argument("--output", type=Path, help="Output .mot path")
    p.add_argument("--name", type=str, default="clip", help="Clip name for header (<=15 chars)")
    p.add_argument("--fps", type=int, default=20)
    args = p.parse_args()
    print("packer: not implemented yet — see docs/mot_format.md")
    if args.input:
        print(f"Input: {args.input}")
    if args.output:
        print(f"Output: {args.output}")
    print(f"Name: {args.name!r}  FPS: {args.fps}")


if __name__ == "__main__":
    main()
