"""BVH file parser: hierarchy, per-joint channels, and motion samples as NumPy."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

import numpy as np


@dataclass
class Joint:
    name: str
    channels: list[str]
    children: list[Joint] = field(default_factory=list)


def _skip_end_site(lines: list[str], i: int) -> int:
    if not lines[i].strip().startswith("End Site"):
        raise ValueError(f"Expected End Site at line {i + 1}")
    i += 1
    if lines[i].strip() != "{":
        raise ValueError(f"Expected '{{' after End Site at line {i + 1}")
    i += 1
    if not lines[i].strip().startswith("OFFSET"):
        raise ValueError(f"Expected OFFSET in End Site at line {i + 1}")
    i += 1
    if lines[i].strip() != "}":
        raise ValueError(f"Expected '}}' closing End Site at line {i + 1}")
    i += 1
    return i


def _parse_joint(lines: list[str], i: int) -> tuple[Joint, int]:
    line = lines[i].strip()
    if line.startswith("ROOT"):
        name = line.split()[1]
    elif line.startswith("JOINT"):
        name = line.split()[1]
    else:
        raise ValueError(f"Expected ROOT or JOINT at line {i + 1}, got: {line!r}")
    i += 1
    if lines[i].strip() != "{":
        raise ValueError(f"Expected '{{' after joint {name} at line {i + 1}")
    i += 1
    if not lines[i].strip().startswith("OFFSET"):
        raise ValueError(f"Expected OFFSET for joint {name} at line {i + 1}")
    i += 1
    chline = lines[i].strip()
    if not chline.startswith("CHANNELS"):
        raise ValueError(f"Expected CHANNELS for joint {name} at line {i + 1}")
    parts = chline.split()
    n = int(parts[1])
    chans = parts[2:]
    if len(chans) != n:
        raise ValueError(f"CHANNELS count mismatch for {name}: expected {n}, got {len(chans)}")
    i += 1
    node = Joint(name=name, channels=chans)
    while lines[i].strip() != "}":
        s = lines[i].strip()
        if s.startswith("JOINT"):
            child, i = _parse_joint(lines, i)
            node.children.append(child)
        elif s.startswith("End Site"):
            i = _skip_end_site(lines, i)
        else:
            raise ValueError(f"Unexpected line in joint {name}: {s!r} at line {i + 1}")
    i += 1
    return node, i


def _parse_hierarchy(lines: list[str]) -> Joint:
    if not lines or lines[0].strip() != "HIERARCHY":
        raise ValueError("BVH must start with HIERARCHY")
    root, end = _parse_joint(lines, 1)
    if end != len(lines):
        trailing = [lines[j].strip() for j in range(end, len(lines)) if lines[j].strip()]
        if trailing:
            raise ValueError(f"Unexpected content after hierarchy: {trailing[:3]}...")
    return root


def _dfs_channel_order(node: Joint) -> list[tuple[str, list[str]]]:
    out: list[tuple[str, list[str]]] = [(node.name, node.channels)]
    for c in node.children:
        out.extend(_dfs_channel_order(c))
    return out


def _parse_motion_block(lines: list[str]) -> tuple[np.ndarray, int, float]:
    if not lines:
        raise ValueError("Empty MOTION section")
    i = 0
    fl = lines[i].strip()
    if not fl.startswith("Frames:"):
        raise ValueError(f"Expected Frames: line, got {fl!r}")
    frame_count = int(fl.split(":", 1)[1].strip())
    i += 1
    ft = lines[i].strip()
    if not ft.startswith("Frame Time:"):
        raise ValueError(f"Expected Frame Time: line, got {ft!r}")
    frame_time = float(ft.split(":", 1)[1].strip())
    i += 1
    data_lines = lines[i : i + frame_count]
    if len(data_lines) != frame_count:
        raise ValueError(f"Expected {frame_count} motion rows, found {len(data_lines)}")
    rows: list[list[float]] = []
    for row_i, row in enumerate(data_lines):
        parts = row.split()
        if not parts:
            raise ValueError(f"Empty motion row at offset {row_i}")
        rows.append([float(x) for x in parts])
    arr = np.asarray(rows, dtype=np.float64)
    return arr, frame_count, frame_time


@dataclass
class BvhData:
    root: Joint
    motion: np.ndarray
    frame_count: int
    frame_time: float
    joint_channel_order: list[tuple[str, list[str]]]

    @property
    def channel_count(self) -> int:
        return sum(len(ch) for _, ch in self.joint_channel_order)

    def channel_index(self, joint_name: str, channel_name: str) -> int:
        idx = 0
        for jname, chans in self.joint_channel_order:
            for ch in chans:
                if jname == joint_name and ch == channel_name:
                    return idx
                idx += 1
        raise KeyError(f"Channel not found: {joint_name}.{channel_name}")

    def iter_joint_channel_indices(self) -> Iterator[tuple[str, str, int]]:
        i = 0
        for jname, chans in self.joint_channel_order:
            for ch in chans:
                yield jname, ch, i
                i += 1


class BvhParser:
    """Parse BVH hierarchy and motion into :class:`BvhData`."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def parse(self, angles_in: str = "degrees") -> BvhData:
        text = self.path.read_text(encoding="utf-8", errors="replace")
        if "MOTION" not in text:
            raise ValueError("BVH file has no MOTION section")
        hier_part, mot_part = text.split("MOTION", 1)
        hier_lines = hier_part.strip().splitlines()
        mot_lines = mot_part.strip().splitlines()
        root = _parse_hierarchy(hier_lines)
        order = _dfs_channel_order(root)
        expected = sum(len(ch) for _, ch in order)
        motion, frame_count, frame_time = _parse_motion_block(mot_lines)
        if motion.ndim != 2 or motion.shape[1] != expected:
            raise ValueError(
                f"Motion width {motion.shape[1] if motion.ndim == 2 else 'bad'} "
                f"!= hierarchy channels {expected}"
            )
        if angles_in == "radians":
            motion = np.rad2deg(motion)
        elif angles_in != "degrees":
            raise ValueError("angles_in must be 'degrees' or 'radians'")
        return BvhData(
            root=root,
            motion=motion,
            frame_count=frame_count,
            frame_time=frame_time,
            joint_channel_order=order,
        )


def main() -> None:
    import argparse

    p = argparse.ArgumentParser(description="Parse a BVH file and print summary.")
    p.add_argument("bvh", type=Path, help="Path to .bvh file")
    p.add_argument(
        "--angles",
        choices=("degrees", "radians"),
        default="degrees",
        help="Interpret rotation channels as degrees or radians (default: degrees)",
    )
    args = p.parse_args()
    data = BvhParser(args.bvh).parse(angles_in=args.angles)
    print(f"File: {args.bvh}")
    print(f"Frames: {data.frame_count}, frame time: {data.frame_time} s")
    print(f"Channels (joint order): {data.channel_count}")
    for jname, ch, k in data.iter_joint_channel_indices():
        col = data.motion[:, k]
        mn, mx = float(np.min(col)), float(np.max(col))
        print(f"  [{k:3d}] {jname}.{ch}: min={mn:.4f} max={mx:.4f}")


if __name__ == "__main__":
    main()
