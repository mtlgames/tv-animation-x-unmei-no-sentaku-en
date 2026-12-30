"""Unit tests for tools/debug/save.py."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import save  # noqa: E402


def make_synthetic_mcd(plain_payload: bytes) -> bytes:
    mcd = bytearray(save.MCD_SIZE)
    mcd[0:2] = b"MC"
    # Slot 0 directory frame at 0x80
    d = 0x80
    mcd[d] = 0x51
    struct.pack_into("<I", mcd, d + 4, save.BLOCK_SIZE)
    mcd[d + 0x0A : d + 0x0A + len(save.SAVE_NAME)] = save.SAVE_NAME
    x = 0
    for i in range(127):
        x ^= mcd[d + i]
    mcd[d + 127] = x
    # Block 1 header at 0x2000
    blk = save.BLOCK_SIZE
    mcd[blk : blk + 4] = b"SC\x11\x01"
    title = "Ｘ　運命の選択".encode("shift_jis")
    mcd[blk + 4 : blk + 4 + len(title)] = title
    mcd[blk + save.PAYLOAD_OFF : blk + save.PAYLOAD_OFF + save.PAYLOAD_SIZE] = save.encode_payload(plain_payload)
    return bytes(mcd)


def test_payload_checksum_roundtrip_and_tamper():
    # Include non-zero bytes at block boundaries (127, 255, ...) to verify stashing works
    plain = bytearray(save.PAYLOAD_SIZE)
    for i in range(0x448):
        plain[i] = (i * 37 + 13) & 0xFF
    enc = save.encode_payload(plain)
    assert enc != bytes(plain)
    dec = save.decode_payload(enc)
    # Bytes 0..0x83F and 0x851..0x87E round-trip; 0x840..0x850 hold the stashed bytes
    assert dec[:0x840] == bytes(plain[:0x840])

    # Flipping any byte in block 0 or block 16 fails verification
    bad0 = bytearray(enc)
    bad0[5] ^= 0x01
    with pytest.raises(ValueError, match="checksum mismatch in block 0"):
        save.decode_payload(bad0)

    bad16 = bytearray(enc)
    bad16[0x842] ^= 0x80
    with pytest.raises(ValueError, match="checksum mismatch in block 16"):
        save.decode_payload(bad16)


def test_edit_unlock_all_preserves_unused_gallery_slots():
    plain = bytearray(save.PAYLOAD_SIZE)
    # Put a realistic mix of 0, 1, 2, 9 in gallery
    for i in range(0x258):
        plain[save.OFF_GALLERY + i] = (0, 1, 2, 9)[i % 4]
    mcd = make_synthetic_mcd(bytes(plain))
    slot, title, decoded = save.read_save(mcd)
    assert slot == 0
    assert "運命の選択" in title

    edited = save.edit_payload(decoded, unlock_all=True)
    new_mcd = save.write_save(mcd, slot, edited)
    _, _, reread = save.read_save(new_mcd)
    assert struct.unpack_from("<H", reread, save.OFF_CLEARED)[0] == 0x07FF
    assert struct.unpack_from("<II", reread, save.OFF_ALL10) == (1, 99999)
    gal = reread[save.OFF_GALLERY : save.OFF_GALLERY + 0x258]
    for i, b in enumerate(gal):
        assert b == (9 if i % 4 == 3 else 1)
