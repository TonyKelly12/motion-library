# `.mot` binary clip format (MOT1)

Little-endian unless noted. Version tag: **MOT1**.

| Field | Size | Description |
|-------|------|-------------|
| Magic | 4 bytes | `0x4D4F5431` — ASCII `"MOT1"` |
| Servo count | 1 byte | Number of servo channels per frame |
| Frame count | 2 bytes | `uint16`, max 65535 frames |
| FPS | 1 byte | Playback rate (integer) |
| Clip name | 16 bytes | Null-terminated ASCII; unused bytes are `0x00` |
| Payload | `servo_count × frame_count` bytes | Interleaved: frame-major, each frame has `servo_count` bytes in channel order |

## Payload layout

For frame `f` and servo index `s` (0-based):

- Byte index in payload: `f * servo_count + s`
- Each value is `uint8` in `0..255` (maps from retargeted degrees per project calibration)

## Implementation notes

- Writers must clamp servo values before packing; log or warn on clipping during retarget.
- Readers should validate `frame_count * servo_count` matches file size minus header (24 bytes).

```
[ magic 4 ][ servo_count 1 ][ frame_count 2 ][ fps 1 ][ name 16 ][ data ... ]
|<------------------------ 24-byte header ------------------------->|
```
