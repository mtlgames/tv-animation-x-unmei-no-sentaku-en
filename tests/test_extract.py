"""Text sources on the original disc and failure cases for the pool walker."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract


@pytest.mark.skipif(not (ROOT / extract.build.CUE).exists() or extract.build.MKPSXISO is None,
                    reason="needs the dump and dumpsxiso")
def test_original_script():
    groups = extract.original()
    extract.check(groups)
    assert {k: len(v) for k, v in groups.items()} == {
        "c_msg": 64, "t_msg": 24, "staff": 415, "save_title": 1,
    }
    assert groups["c_msg"][6]["jp"] == "プロヴィデンス　ヘヴン"
    assert groups["c_msg"][-1]["jp"] == "暗黒拳"
    assert groups["t_msg"][0]["jp"] == "メニューを選んでください"
    assert groups["t_msg"][11]["jp"] == "コマンド、PSY消費量が違います"
    staff = groups["staff"]
    assert sum(not r["jp"] for r in staff) == 103
    assert sum(r["bytes"] for r in staff) == 9404
    assert staff[2]["jp"] == "KAMUI SHIROU{tab}KENICHI SUZUMURA"
    assert staff[3]["jp"] == "司狼　神威{tab}鈴村　健一"
    assert staff[68]["jp"] == "　奥田　佳子{tab}江本　正弘{tab}"
    assert staff[332]["jp"].endswith("K-ROCK ")
    assert staff[-1]["jp"] == "©ＢＡＮＤＡＩ 2002"
    assert groups["save_title"][0]["jp"] == "Ｘ　ＴＶ　ａｎｉｍａｔｉｏｎ　エックス　運命の選択"


@pytest.mark.parametrize("data, offsets, error", [
    ("ffff 0000 ffff 0000", [0, 2], "pointer"),
    ("ffff 0000 ffff 0000", [0], "incomplete"),
    ("ffff 0100", [0], "padding"),
    ("ff7f ffff", [0], "unmapped"),
    ("0000 0000", [0], "ran off end"),
])
def test_invalid_pool(data, offsets, error):
    data = bytes.fromhex(data)
    with pytest.raises(ValueError, match=error):
        extract.decode_lines(data, "staff", "S", enumerate(offsets), 0, len(data), 4)


def test_stale_script(tmp_path):
    source = {"c_msg": [dict(id="C:0000", jp="なし")]}
    path = tmp_path / "c_msg.json"
    path.write_text('[{"id":"C:0000","jp":"投げ"}]', encoding="utf-8")
    with pytest.raises(ValueError, match="C:0000 jp differs"):
        extract.check(source, tmp_path)
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="expected 1 rows"):
        extract.check(source, tmp_path)
