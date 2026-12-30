"""The picture-text drawer: nothing is clipped, and merged credit rows stay blank."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import english
import gfx


@pytest.mark.parametrize("text", ["*Reversal", "*Clone move", "*Power-up"])
def test_squeezed_text_keeps_its_last_letter(text):
    """The notes at the right edge of the command lists once lost it: squeezed ink came out wider than its box."""
    whole = gfx.ink(text, "narrow", 14)
    drawn = gfx.layout((22, 46), text, "narrow", 14, least=.66, align="l")
    ends = [np.flatnonzero(a.max(0) > .3) for a in (whole, drawn)]
    assert ends[1][-1] < 46
    # the last letter's share of the ink is the same in both
    share = [a[:, -(a.shape[1] // 10):].sum() / a.sum() for a in (whole, drawn[:, :ends[1][-1] + 1])]
    assert share[1] == pytest.approx(share[0], abs=.05)


def test_text_that_cannot_fit_is_refused():
    with pytest.raises(ValueError):
        gfx.layout((22, 46), "a note far too long for the cell", "narrow", 14)


def test_a_deleted_picture_row_is_noticed():
    """The drawer only knew the rows still in script/, so a deleted one left its Japanese picture and passed."""
    ids = gfx.inventory()
    assert {k for k in gfx.rows() if k[0] in "GL"} <= ids
    gfx.compare(ids)
    for lost in ("G:0_TT01.D#31", "L:0:01:name"):
        with pytest.raises(ValueError, match=lost):
            gfx.compare(ids - {lost})


def test_only_credits_can_be_merged():
    assert english.columns({"id": "S:0001", "jp": "名前", "en": english.MERGED}) == []
    with pytest.raises(ValueError):
        english.columns({"id": "C:0001", "jp": "名前", "en": english.MERGED})
