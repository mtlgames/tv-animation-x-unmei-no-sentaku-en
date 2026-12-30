# Save File Layout (`BISLPS-03459`)

Verified by MIPS disassembly of `1_PFS.B` (`mcard_w` at `0x800B1FA4..0x800B25B0`, `mcard_r` at `0x800B25B4..0x800B2A38`, checksum encode `0x800B1D08` and decode `0x800B1D60`) and `SLPS_034.59` (`0x80023C2C..0x80023DC0`).

## PS1 Memory Card Container (`.mcd`, 131,072 bytes = 16 × 8,192 B blocks)
- Block 0 (`0x0000..0x1FFF`): Memory card header (`0x0000..0x007F`, `"MC"`) + 15 directory frames (`0x0080 + slot * 0x80` for `slot = 0..14`).
  - Active first block: `frame[0] = 0x51`, `frame[0x04..0x07]` = file size (`0x00002000`, 1 block), `frame[0x0A..0x1E]` = filename `"BISLPS-03459-X\0..."`, `frame[0x7F]` = XOR of `frame[0x00..0x7E]`.
- Data block `slot + 1` (`(slot + 1) * 0x2000`, 8,192 bytes):
  - `+0x000..+0x07F` (128 B): PS1 `SC` save header (`"SC"`, `0x11` = 1 icon frame, `0x01` = 1 block, `+0x04..+0x43` = 64-byte Shift-JIS save title, `+0x60..+0x7F` = 16-color 15-bit icon CLUT).
  - `+0x080..+0x0FF` (128 B): 16×16 4bpp save icon frame (`0_ICON.D`).
  - `+0x100..+0x97F` (**2,176 bytes = `0x880`**, 17 × 128-byte frames): **XOR-protected game payload** (`0x980` total written bytes from block start).
  - `+0x980..+0x1FFF`: zero padding.

## Checksum Algorithm (`1_PFS.B` `0x800B1D08` / `0x800B1D60`)
Operates in place on the `0x880`-byte payload buffer `buf` (`block_base + 0x100`):
- **Encode (`0x800B1D08`):** For `i = 0 .. 16` (`0x11` blocks of 128 bytes):
  1. `x = XOR(buf[i*128 + 0 .. i*128 + 126])` (127 bytes).
  2. `buf[0x840 + i] = buf[i*128 + 127]` (stash original byte 127).
  3. `buf[i*128 + 127] = x` (store XOR checksum in byte 127).
  Note: block 16 covers `0x800..0x87F`, so `buf[0x840..0x850]` is inside block 16 and is itself covered by `buf[0x87F]`.
- **Decode / Verify (`0x800B1D60`):** For `i = 0 .. 16`:
  1. `x = XOR(buf[i*128 + 0 .. i*128 + 126])`.
  2. If `buf[i*128 + 127] != x`: reject as corrupted (returns `0`).
  3. Restore `buf[i*128 + 127] = buf[0x840 + i]`.
  Returns `1` if all 17 blocks pass.

## Decoded Payload Layout (`0x880` bytes, offsets relative to payload start = block `+0x100`)

| Offset | Size | RAM Dest | Description |
|---|---:|---|---|
| `0x000..0x0EB` | `0xEC` (236 B) | `0x80028C60` (`0x80023D14`) | Options, controller config, and progress flags |
| `  +0x0C8` | 2 B (`u16`) | `0x8002855A` (`+0x52`) | Cleared characters bitmask (bits `0..10`; `0x07FF` = all 11 fighters) |
| `  +0x0CA` | 2 B (`u16`) | `0x80028564` (`+0x5C`) | Progress/mode flags |
| `  +0x0CC..0x0CF` | 4 B (`4×u8`) | `0x80028566..69` (`+0x5E..61`) | Alternate costume unlock flags (Kamui, Fuma, Seishiro, etc.) |
| `  +0x0D0` | 4 B (`u32`) | `0x8002856C` (`+0x64`) | All-10-cleared flag (`1` unlocks 11th fighter Kakyo & Dream stages) |
| `  +0x0D4` | 4 B (`u32`) | `0x80028570` (`+0x68`) | Gallery points (`u32`) |
| `  +0x0D8..0x0DB` | 4 B (`4×u8`) | `0x80028578..7B` (`+0x70..73`) | Extra unlock flags |
| `  +0x0E2` | 2 B (`s16`) | `0x80028D42` | Dragons of Heaven ending watched flag (`>= 2` skips auto-playing `ED_1.STR`) |
| `  +0x0E4` | 2 B (`s16`) | `0x80028D44` | Dragons of Earth ending watched flag (`!= 0` skips auto-playing `ED_2.STR`) |
| `  +0x0E6` | 2 B (`s16`) | `0x80028D46` | Ending/credits state flag |
| `0x0EC..0x1EB` | `0x100` (256 B) | `0x80028D60` (`0x80023DAC`) | Battle records / character stats |
| `0x1EC..0x447` | `0x25C` (604 B) | `0x800289D0` (`0x80023DA0`) | Gallery unlock table: 15 rows × 40 bytes (`0x258` B) + 4-byte tail |
| `  +0x1EC + r*40 + c` | 1 B (`u8`) | `0x800289D0 + r*40 + c` | `0` = locked (buyable), `1` = unlocked, `2` = secret-locked, `9` = unused slot. Row 14 (`+0x230`): `+0x250` = `ED_1.STR`, `+0x251` = `ED_2.STR` |
| `0x448..0x83F` | `0x3F8` | — | Unused zero padding |
| `0x840..0x850` | 17 B | — | Stashed original byte 127 of each of the 17 × 128-byte frames |
