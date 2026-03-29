"""Print BVH hierarchy, per-bone channels, frame info, and per-channel min/max."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from .bvh_parser import BvhParser, Joint


def _print_tree(node: Joint, depth: int = 0) -> None:
    pad = "  " * depth
    ch = " ".join(node.channels)
    print(f"{pad}{node.name}  [{ch}]")
    for c in node.children:
        _print_tree(c, depth + 1)


def main() -> None:
    p = argparse.ArgumentParser(description="Inspect a BVH file (bones, channels, motion stats).")
    p.add_argument("bvh", type=Path, help="Path to .bvh file")
    p.add_argument(
        "--angles",
        choices=("degrees", "radians"),
        default="degrees",
        help="Interpret rotation channels as degrees or radians",
    )
    args = p.parse_args()
    data = BvhParser(args.bvh).parse(angles_in=args.angles)

    print(f"File: {args.bvh.resolve()}")
    print(f"Frames: {data.frame_count}  Frame time: {data.frame_time} s  FPS: {1.0 / data.frame_time:.6g}")
    print()
    print("Hierarchy (channels per joint):")
    _print_tree(data.root)
    print()
    print("Flat channel order (index -> joint.channel):")
    for jname, ch, k in data.iter_joint_channel_indices():
        col = data.motion[:, k]
        mn, mx = float(np.min(col)), float(np.max(col))
        label = f"{jname}.{ch}"
        print(f"  [{k:4d}] {label:32s} min={mn:12.5f}  max={mx:12.5f}")


if __name__ == "__main__":
    main()
