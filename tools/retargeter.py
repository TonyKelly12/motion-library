"""Retarget BVH joint channels to servo uint8 / degree space (Phase 2)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Literal


@dataclass
class RetargetConfig:
    """Maps one source bone channel to one servo index."""

    source_bone: str
    source_axis: str
    servo_index: int
    deg_min: float
    deg_max: float
    invert: bool = False
    trim_offset_deg: float = 0.0
    smoothing_method: Literal["none", "moving_average", "savgol"] = "none"
    window_size: int = 5


def main() -> None:
    p = argparse.ArgumentParser(description="Retarget motion (stub — implement in Phase 2).")
    p.add_argument("--config", type=str, help="Path to TOML retarget config")
    args = p.parse_args()
    print("retargeter: not implemented yet; use preview_retarget / pipeline in Phase 2.")
    if args.config:
        print(f"Config path: {args.config}")


if __name__ == "__main__":
    main()
