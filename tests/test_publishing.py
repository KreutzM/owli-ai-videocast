import json
from pathlib import Path

import pytest

from owli_pipeline import publishing
from owli_pipeline.validation import ROOT


def test_all_six_publication_drafts():
    paths = sorted((ROOT / "episodes").glob("*/*/publishing.json"))
    assert len(paths) >= 6
    for path in paths:
        metadata, episode, _ = publishing.load_publication(path)
        assert publishing.chapters(episode, metadata).startswith("00:00 ")


def test_chapter_offset_and_spacing():
    episode = {
        "durationMs": 60000,
        "branding": {"introMs": 5000, "outroMs": 10000},
        "scenes": [{"id": "a", "startMs": 10000, "heading": "A"},
                   {"id": "b", "startMs": 25000, "heading": "B"}],
    }
    metadata = {"openingChapter": "Intro", "chapterSceneIds": ["a", "b"]}
    assert publishing.chapters(episode, metadata) == "00:00 Intro\n00:15 A\n00:30 B"
    metadata["chapterSceneIds"] = ["b", "a"]
    with pytest.raises(ValueError, match="Chapters"):
        publishing.chapters(episode, metadata)


def test_package_and_no_overwrite(tmp_path, monkeypatch):
    metadata_path = ROOT / "episodes/02-entstehung-von-waybuddy/en/publishing.json"
    _, episode, _ = publishing.load_publication(metadata_path)
    monkeypatch.setattr(publishing, "_probe", lambda _: publishing._duration(episode))
    video, srt, thumb = (tmp_path / name for name in ("x.mp4", "x.srt", "x.png"))
    video.write_bytes(b"mock video")
    thumb.write_bytes(b"mock thumbnail")
    srt.write_text("1\n00:00:05,000 --> 00:00:06,000\n<script> & text\n")
    output = tmp_path / "out"
    publishing.prepare_publication(metadata_path, video, srt, thumb, output)
    assert (output / "video.mp4").read_bytes() == video.read_bytes()
    assert "&lt;script&gt; &amp; text" in (output / "transcript.html").read_text()
    assert json.loads((output / "youtube.json").read_text())["privacyStatus"] == "private"
    assert "video.mp4" in (output / "checksums.sha256").read_text()
    with pytest.raises(ValueError, match="already exists"):
        publishing.prepare_publication(metadata_path, video, srt, thumb, output)


@pytest.mark.parametrize("text", [
    "",
    "1\n00:00:05,000 --> 00:00:06,000\nToo late\n",
    "1\n00:00:00,000 --> 00:00:02,000\nA\n\n2\n"
    "00:00:01,000 --> 00:00:03,000\nB\n",
])
def test_invalid_srt(tmp_path: Path, text: str):
    path = tmp_path / "x.srt"
    path.write_text(text)
    with pytest.raises(ValueError):
        publishing.read_subtitles(path, 5.0)
