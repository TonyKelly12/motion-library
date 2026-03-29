"""Plot original vs retargeted channels for tuning (Phase 2)."""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="Preview retargeted motion vs source BVH (Phase 2).")
    p.add_argument("bvh", type=Path, help="Input .bvh file")
    p.add_argument("--config", type=Path, help="TOML retarget configuration")
    p.add_argument("--out", type=Path, help="Optional PNG output path")
    args = p.parse_args()
    print("preview_retarget: not implemented yet (matplotlib plots in Phase 2).")
    print(f"BVH: {args.bvh}")
    if args.config:
        print(f"Config: {args.config}")
    if args.out:
        print(f"Out: {args.out}")


if __name__ == "__main__":
    main()
