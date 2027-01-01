"""The tutorial's voice lines: samples in 4_TCgNN.V (guide g: 0 Seiichiro, 1 Satsuki; bank NN: 0 intro, then lesson 1..13).

    python -X utf8 tools/voices.py      decode them to work/voices/V_g_NN_p.wav (p = program; needs build.py --identity)
"""
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K0, K1 = (0, 60, 115, 98, 122), (0, 0, -52, -55, -60)
RATE = round(44100 * 2 ** ((60 - 90 - 57 / 128) / 12))  # played at note 60; every tone's centre is 90 + 57/128


def samples(vab):
    """ADPCM body of each program's only tone, in program order."""
    programs, _, count = struct.unpack_from("<3H", vab, 0x12)
    sizes = 0x820 + programs * 512
    size = [8 * n for n in struct.unpack_from("<256H", vab, sizes)][1:count + 1]
    out = []
    for p in range(programs):
        v, = struct.unpack_from("<h", vab, 0x820 + p * 512 + 22)
        start = sizes + 512 + sum(size[:v - 1])
        out.append(vab[start:start + size[v - 1]])
    return out


def pcm(body):
    out, a, b = [], 0, 0
    for i in range(0, len(body) - 15, 16):
        shift, f = max(12 - (body[i] & 15), 0), min(body[i] >> 4, 4)
        for byte in body[i + 2:i + 16]:
            for n in (byte & 15, byte >> 4):
                v = ((n - 16 if n > 7 else n) << shift) + (a * K0[f] + b * K1[f] + 32 >> 6)
                a, b = max(-32768, min(32767, v)), a
                out.append(a)
        if body[i + 1] & 1:
            break
    return out


if __name__ == "__main__":
    out = ROOT / "work/voices"
    out.mkdir(parents=True, exist_ok=True)
    for guide in (0, 1):
        for bank in range(14):
            path, = (ROOT / "work/disc-identity/assets").glob(f"????_4_TC{guide}{bank:02d}.V")
            for p, body in enumerate(samples(path.read_bytes())):
                data = pcm(body)
                name = f"V_{guide}_{bank:02d}_{p}"
                with wave.open(str(out / f"{name}.wav"), "wb") as w:
                    w.setparams((1, 2, RATE, 0, "NONE", ""))
                    w.writeframes(struct.pack(f"<{len(data)}h", *data))
                print(f"{name}\t{len(data) / RATE:.2f}")
