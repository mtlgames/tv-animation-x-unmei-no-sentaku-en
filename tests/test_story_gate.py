"""The story pass counts only for the text it read."""
import hashlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batches


def test_script_edited_after_the_story_pass_is_noticed(tmp_path, monkeypatch):
    script, saved, manifest = tmp_path / "script", tmp_path / "chapters", tmp_path / "manifest.tsv"
    shutil.copytree(batches.SCRIPT, script)
    monkeypatch.setattr(batches, "SCRIPT", script)
    assert batches.chapters(batches.ROOT / "docs/synopsis.md", saved) == 0
    rows = [f"{p.stem}\t{p}\t{hashlib.sha1(p.read_bytes()).hexdigest()}\t0\n" for p in sorted(saved.glob("*.txt"))]
    manifest.write_text("".join(rows), encoding="utf8")
    assert batches.unreviewed(manifest) == []

    movie = script / "fmv.tsv"
    movie.write_bytes(movie.read_bytes().replace(b"Sorry I'm late!", b"I'm right on time!"))
    assert batches.unreviewed(manifest) == ["01_movie_endings.txt"]

    manifest.write_text("".join(rows[:-1]), encoding="utf8")
    assert batches.unreviewed(manifest) == ["01_movie_endings.txt", "05_tutorial_speech.txt"]
