"""Single entry: BVH → retarget → smooth → pack → `.mot` (Phase 3)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser(description="Run full motion pipeline from a TOML config.")
    p.add_argument("config", type=Path, help="Path to per-clip TOML (see configs/)")
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse config only; do not write outputs",
    )
    args = p.parse_args()
    if sys.version_info >= (3, 11):
        import tomllib as _toml
    else:
        import tomli as _toml

    data = _toml.loads(args.config.read_text(encoding="utf-8"))
    print("pipeline: stub — wire bvh_parser, retargeter, packer in Phase 3.4.")
    print(f"Config sections: {list(data.keys())}")
    if args.dry_run:
        print("Dry run: no outputs written.")
    else:
        print("Use --dry-run until pipeline is implemented.")


if __name__ == "__main__":
    main()
