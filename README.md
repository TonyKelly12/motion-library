# MeshForge Motion Library

Offline pipeline: **BVH** (iClone / mocap) → retarget → **`.mot`** binary clips → **`motion_clips.h`** for ESP32.

## Python environment

Requires Python 3.10+.

```bash
cd motion-library
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python3 -m pip install --upgrade pip setuptools wheel
pip install -e .
```

If `python3 -m venv` fails (missing `ensurepip`), install your OS `python3-venv` package, then retry.

If `pip install -e .` errors about missing `build_editable`, upgrade `setuptools` to 64+ (see command above).

## Layout

| Path | Purpose |
|------|---------|
| `raw_bvh/` | Exported BVH from iClone |
| `retargeted/` | Intermediate retargeted data (optional) |
| `binary_clips/` | Packed `.mot` files |
| `configs/` | Per-clip TOML for `tools/pipeline.py` |
| `docs/` | Format specs (e.g. `mot_format.md`) |
| `tools/` | CLI scripts |
| `esp32/desk-robot-motion/` | PlatformIO firmware (motion player) |

## Tools (CLI)

Run from `motion-library` with `python -m tools.<name> --help`:

- `bvh_inspect` — hierarchy, channels, frame stats
- `bvh_parser` — library API (import `tools.bvh_parser`)
- `retargeter`, `preview_retarget`, `packer`, `mot_inspect`, `pipeline`, `generate_c_header`

## Firmware

Arduino-ESP32 uses `src/main.cpp` (C++). Build with PlatformIO:

```bash
cd esp32/desk-robot-motion
pio run
```

Full pipeline and README expansion are tracked in the project task list (Phase 7.5).
