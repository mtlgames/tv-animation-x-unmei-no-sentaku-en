"""PS1 Memory Card (.mcd) save editor for TV Animation X: Unmei no Sentaku (SLPS-03459).

Usage:
    python -X utf8 tools/debug/save.py inspect CARD.mcd
    python -X utf8 tools/debug/save.py edit BASE.mcd OUT.mcd --unlock-all --points 99999
    python -X utf8 tools/debug/save.py edit BASE.mcd OUT.mcd --cleared 0x07FF --all10 1 --costumes 1

See tools/debug/save_layout.md for the verified binary layout and 17-block XOR checksum.
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

MCD_SIZE = 128 * 1024
BLOCK_SIZE = 8192
FRAME_SIZE = 128
SAVE_NAME = b"BISLPS-03459-X"
PAYLOAD_OFF = 0x100
PAYLOAD_SIZE = 0x880
NUM_BLOCKS = 0x11  # 17 × 128-byte blocks = 0x880
STASH_OFF = 0x840

OFF_CLEARED = 0x0C8   # u16
OFF_COSTUMES = 0x0CC  # 4 × u8
OFF_ALL10 = 0x0D0     # u32
OFF_POINTS = 0x0D4    # u32
OFF_END_HEAVEN = 0x0E2  # s16
OFF_END_EARTH = 0x0E4   # s16
OFF_GALLERY = 0x1EC   # 15 × 40 bytes = 0x258 bytes


def encode_payload(plain: bytes | bytearray) -> bytes:
    """Apply 1_PFS.B 0x800B1D08 checksum transform to a 0x880-byte decoded payload."""
    if len(plain) != PAYLOAD_SIZE:
        raise ValueError(f"payload must be {PAYLOAD_SIZE:#x} bytes, got {len(plain):#x}")
    buf = bytearray(plain)
    for i in range(NUM_BLOCKS):
        base = i * FRAME_SIZE
        xor_val = 0
        for j in range(FRAME_SIZE - 1):
            xor_val ^= buf[base + j]
        buf[STASH_OFF + i] = buf[base + FRAME_SIZE - 1]
        buf[base + FRAME_SIZE - 1] = xor_val
    return bytes(buf)


def decode_payload(encoded: bytes | bytearray) -> bytes:
    """Verify and reverse 1_PFS.B 0x800B1D60 checksum transform on a 0x880-byte payload."""
    if len(encoded) != PAYLOAD_SIZE:
        raise ValueError(f"payload must be {PAYLOAD_SIZE:#x} bytes, got {len(encoded):#x}")
    buf = bytearray(encoded)
    for i in range(NUM_BLOCKS):
        base = i * FRAME_SIZE
        xor_val = 0
        for j in range(FRAME_SIZE - 1):
            xor_val ^= buf[base + j]
        if buf[base + FRAME_SIZE - 1] != xor_val:
            raise ValueError(
                f"checksum mismatch in block {i}: expected {xor_val:#04x}, got {buf[base + FRAME_SIZE - 1]:#04x}"
            )
        buf[base + FRAME_SIZE - 1] = buf[STASH_OFF + i]
    return bytes(buf)


def find_save_slot(mcd: bytes | bytearray) -> int:
    """Return 0-based slot index (0..14) holding BISLPS-03459, or raise LookupError."""
    if len(mcd) != MCD_SIZE:
        raise ValueError(f"memory card must be {MCD_SIZE} bytes, got {len(mcd)}")
    if mcd[0:2] != b"MC":
        raise ValueError("not a formatted PS1 memory card (missing MC header)")
    for slot in range(15):
        dir_off = (slot + 1) * FRAME_SIZE
        status = mcd[dir_off]
        if status != 0x51:
            continue
        name = mcd[dir_off + 0x0A : dir_off + 0x0A + 20].split(b"\0", 1)[0]
        if name == SAVE_NAME:
            return slot
    raise LookupError(f"save {SAVE_NAME.decode()} not found in memory card")


def read_save(mcd: bytes | bytearray) -> tuple[int, str, bytes]:
    """Return (slot, shift_jis_title, decoded_payload) for BISLPS-03459."""
    slot = find_save_slot(mcd)
    blk = (slot + 1) * BLOCK_SIZE
    if mcd[blk : blk + 2] != b"SC":
        raise ValueError(f"slot {slot} missing SC header")
    title = mcd[blk + 4 : blk + 0x44].split(b"\0", 1)[0].decode("shift_jis", errors="replace")
    payload = decode_payload(mcd[blk + PAYLOAD_OFF : blk + PAYLOAD_OFF + PAYLOAD_SIZE])
    return slot, title, payload


def write_save(mcd: bytes | bytearray, slot: int, plain_payload: bytes | bytearray) -> bytes:
    """Return a copy of mcd with slot's payload re-encoded with valid checksums."""
    out = bytearray(mcd)
    blk = (slot + 1) * BLOCK_SIZE
    out[blk + PAYLOAD_OFF : blk + PAYLOAD_OFF + PAYLOAD_SIZE] = encode_payload(plain_payload)
    return bytes(out)


def edit_payload(
    plain: bytes,
    *,
    unlock_all: bool = False,
    cleared: int | None = None,
    all10: int | None = None,
    points: int | None = None,
    costumes: bool | None = None,
    end_heaven: int | None = None,
    end_earth: int | None = None,
) -> bytes:
    buf = bytearray(plain)
    if unlock_all:
        struct.pack_into("<H", buf, OFF_CLEARED, 0x07FF)
        buf[OFF_COSTUMES : OFF_COSTUMES + 4] = b"\x01\x01\x01\x01"
        struct.pack_into("<I", buf, OFF_ALL10, 1)
        struct.pack_into("<I", buf, OFF_POINTS, 99999)
        struct.pack_into("<hh", buf, OFF_END_HEAVEN, 2, 1)
        for i in range(0x258):
            if buf[OFF_GALLERY + i] in (0, 2):
                buf[OFF_GALLERY + i] = 1
    if cleared is not None:
        struct.pack_into("<H", buf, OFF_CLEARED, cleared & 0xFFFF)
    if all10 is not None:
        struct.pack_into("<I", buf, OFF_ALL10, all10)
    if points is not None:
        struct.pack_into("<I", buf, OFF_POINTS, points)
    if costumes is not None:
        val = 1 if costumes else 0
        buf[OFF_COSTUMES : OFF_COSTUMES + 4] = bytes([val] * 4)
    if end_heaven is not None:
        struct.pack_into("<h", buf, OFF_END_HEAVEN, end_heaven)
    if end_earth is not None:
        struct.pack_into("<h", buf, OFF_END_EARTH, end_earth)
    return bytes(buf)


def summarize(slot: int, title: str, plain: bytes) -> str:
    cleared = struct.unpack_from("<H", plain, OFF_CLEARED)[0]
    costumes = list(plain[OFF_COSTUMES : OFF_COSTUMES + 4])
    all10, points = struct.unpack_from("<II", plain, OFF_ALL10)
    end_h, end_e = struct.unpack_from("<hh", plain, OFF_END_HEAVEN)
    gal = plain[OFF_GALLERY : OFF_GALLERY + 0x258]
    unlocked = sum(1 for b in gal if b == 1)
    total = sum(1 for b in gal if b != 9)
    return (
        f"slot={slot} title={title!r}\n"
        f"  cleared={cleared:#06x} all10={all10} costumes={costumes} points={points}\n"
        f"  end_heaven={end_h} end_earth={end_e} gallery={unlocked}/{total} unlocked"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Edit PS1 memory card saves for SLPS-03459")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ins = sub.add_parser("inspect", help="Verify checksum and print save summary")
    p_ins.add_argument("card", type=Path)

    p_ed = sub.add_parser("edit", help="Edit a game-written .mcd save and fix checksums")
    p_ed.add_argument("src", type=Path)
    p_ed.add_argument("dst", type=Path)
    p_ed.add_argument("--unlock-all", action="store_true", help="Unlock all fighters, costumes, stages, endings, and gallery items")
    p_ed.add_argument("--cleared", type=lambda s: int(s, 0), default=None, help="Cleared characters bitmask (e.g. 0x07FF)")
    p_ed.add_argument("--all10", type=int, default=None, help="All-10-cleared flag (0 or 1)")
    p_ed.add_argument("--points", type=int, default=None, help="Gallery points")
    p_ed.add_argument("--costumes", type=int, choices=(0, 1), default=None, help="Alternate costumes unlocked (0 or 1)")
    p_ed.add_argument("--end-heaven", type=int, default=None)
    p_ed.add_argument("--end-earth", type=int, default=None)

    args = ap.parse_args(argv)
    if args.cmd == "inspect":
        slot, title, plain = read_save(args.card.read_bytes())
        print(summarize(slot, title, plain))
        return 0

    src_bytes = args.src.read_bytes()
    slot, title, plain = read_save(src_bytes)
    edited = edit_payload(
        plain,
        unlock_all=args.unlock_all,
        cleared=args.cleared,
        all10=args.all10,
        points=args.points,
        costumes=None if args.costumes is None else bool(args.costumes),
        end_heaven=args.end_heaven,
        end_earth=args.end_earth,
    )
    out_bytes = write_save(src_bytes, slot, edited)
    # Self-verify before writing
    v_slot, v_title, v_plain = read_save(out_bytes)
    assert v_slot == slot and v_plain[:STASH_OFF] == edited[:STASH_OFF]
    args.dst.parent.mkdir(parents=True, exist_ok=True)
    args.dst.write_bytes(out_bytes)
    print(summarize(v_slot, v_title, v_plain))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
