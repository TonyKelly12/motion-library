"""Emit `motion_clips.h` from a directory of `.mot` files (Phase 3)."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(
        description="Generate C header with PROGMEM clip arrays (Phase 3.5)."
    )
    p.add_argument(
        "mot_dir",
        type=Path,
        help="Directory containing .mot files",
    )
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("motion_clips.h"),
        help="Output header path",
    )
    args = p.parse_args()
    print("generate_c_header: not implemented yet.")
    print(f"Input dir: {args.mot_dir}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
