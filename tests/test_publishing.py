import json
from copy import deepcopy
from pathlib import Path

import pytest
from owli_pipeline import publishing
from owli_pipeline.validation import ROOT


def test_publication_drafts():
    paths = sorted((ROOT / "episodes").glob("*/*/publishing.json"))
    assert len(paths) >= 6
    for path in paths:
        metadata, episode, _ = publishing.load_publication(path)
        assert publishing.chapters(episode, metadata).startswith("00:00 ")
        assert {"video", "subtitles"} <= metadata["media"].keys()
        if "thumbnail" in metadata["media"]:
            assert Path(metadata["media"]["thumbnail"]["path"]).suffix in {".jpg", ".jpeg", ".png"}
        else:
            assert metadata["thumbnail"]["asset"].startswith("assets/approved/")


def test_chapters_use_render_frame_offsets():
    episode = {
        "durationMs": 60000,
        "branding": {"introMs": 4999, "outroMs": 10000, "pauseBeforeOutroMs": 2000},
        "scenes": [{"id": "a", "startMs": 9999, "heading": "A"},
                   {"id": "b", "startMs": 25000, "heading": "B"}],
    }
    metadata = {"openingChapter": "Intro", "chapterSceneIds": ["a", "b"], "outroChapter": "Credit"}
    assert publishing.chapters(episode, metadata) == (
        "00:00 Intro\n00:15 A\n00:30 B\n01:07 Credit"
    )
    metadata["chapterSceneIds"] = ["b", "a"]
    with pytest.raises(ValueError, match="Chapters"):
        publishing.chapters(episode, metadata)


def test_package_checks_hashes_and_refuses_to_overwrite(tmp_path, monkeypatch):
    metadata_path = ROOT / "episodes/02-entstehung-von-waybuddy/de/publishing.json"
    metadata, episode, manifest = publishing.load_publication(metadata_path)
    metadata_path = tmp_path / "publishing.json"
    metadata_path.write_text(json.dumps(metadata))
    monkeypatch.setattr(publishing, "load_publication", lambda _: (metadata, episode, manifest))
    monkeypatch.setattr(publishing, "_probe", lambda *_: publishing._duration(episode))
    monkeypatch.setattr(publishing, "_check_thumbnail", lambda _: None)
    monkeypatch.setattr(publishing, "render_thumbnail", lambda _, path: path.write_bytes(b"cover"))
    video, srt = (tmp_path / name for name in ("x.mp4", "x.srt"))
    video.write_bytes(b"mock video")
    srt.write_text("1\n00:00:05,000 --> 00:00:06,000\n<script> & text\n")
    output = tmp_path / "out"
    with pytest.raises(ValueError, match="SHA-256 mismatch for assigned video"):
        publishing.prepare_publication(metadata_path, video, srt, None, output)
    assert not output.exists()
    metadata["media"]["video"]["sha256"] = publishing._digest(video)
    metadata["media"]["subtitles"]["sha256"] = publishing._digest(srt)

    publishing.prepare_publication(metadata_path, video, srt, None, output)
    assert (output / "video.mp4").read_bytes() == video.read_bytes()
    assert (output / "thumbnail.jpg").read_bytes() == b"cover"
    transcript = (output / "transcript.html").read_text()
    assert "video.mp4#t=5.000" in transcript
    assert "&lt;script&gt; &amp; text" in transcript
    assert json.loads((output / "youtube.json").read_text())["privacyStatus"] == "private"
    for line in (output / "checksums.sha256").read_text().splitlines():
        digest, file = line.split("  ")
        assert publishing._digest(output / file) == digest
    with pytest.raises(ValueError, match="already exists"):
        publishing.prepare_publication(metadata_path, video, srt, None, output)

    artwork = tmp_path / "data/approved-frame.jpg"
    artwork.parent.mkdir()
    artwork.write_bytes(b"episode frame")
    metadata["media"]["thumbnail"] = {"path": "data/approved-frame.jpg", "sha256": "0" * 64}
    monkeypatch.setattr(publishing, "ROOT", tmp_path)
    pinned_output = tmp_path / "pinned"
    with pytest.raises(ValueError, match="SHA-256 mismatch for assigned thumbnail"):
        publishing.prepare_publication(metadata_path, video, srt, None, pinned_output)
    assert not pinned_output.exists()
    metadata["media"]["thumbnail"]["sha256"] = publishing._digest(artwork)
    publishing.prepare_publication(metadata_path, video, srt, None, pinned_output)
    assert (pinned_output / "thumbnail.jpg").read_bytes() == artwork.read_bytes()


@pytest.mark.parametrize("text", [
    "",
    "1\n00:00:05,000 --> 00:00:06,000\nToo late\n",
    "1\n00:00:00,000 --> 00:00:02,000\nA\n\n2\n00:00:01,000 --> 00:00:03,000\nB\n",
    "1\n00:00:00,000 --> 00:00:02,000\n\n2\n00:00:02,000 --> 00:00:03,000\nB\n",
])
def test_invalid_srt(tmp_path: Path, text: str):
    path = tmp_path / "x.srt"
    path.write_text(text)
    with pytest.raises(ValueError):
        publishing.read_subtitles(path, 5.0)


def test_funding_cues_follow_the_pause_and_cover_the_narration():
    episode = {
        "branding": {"introMs": 5000, "pauseBeforeOutroMs": 2000, "outroMs": 10000,
                     "narration": "credit.wav"},
        "durationMs": 60000,
    }
    cues = [{"startMs": 5160, "endMs": 6000, "text": "Start"}]
    with pytest.raises(ValueError, match="does not cover"):
        publishing._release_cues(cues, {}, episode, 77.0, 5000)
    metadata = {"fundingCaptions": [{"startMs": 500, "endMs": 5100, "text": "Credit"}]}
    result = publishing._release_cues(cues, metadata, episode, 77.0, 5000)
    assert result[-1] == {"startMs": 67500, "endMs": 72100, "text": "Credit"}
    overrun = [{"startMs": 64500, "endMs": 66000, "text": "Pause"}]
    with pytest.raises(ValueError, match="runs into"):
        publishing._release_cues(overrun, metadata, episode, 77.0, 5000)


def test_less_than_one_frame_of_caption_text_remains_readable():
    cues = [
        {"startMs": 0, "endMs": 20, "text": "A"},
        {"startMs": 40, "endMs": 2600, "text": "somewhat longer speech turn."},
    ]
    assert publishing._readable_cues(cues) == [
        {"startMs": 0, "endMs": 2600, "text": "A somewhat longer speech turn."},
    ]
    assert cues[0]["endMs"] == 20


def test_probe_rejects_subtitles_and_wrong_audio_language(monkeypatch):
    data = {
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080,
             "avg_frame_rate": "30/1", "start_time": "0", "duration": "15"},
            {"codec_type": "audio", "codec_name": "aac", "tags": {"language": "eng"},
             "start_time": "0", "duration": "15"},
        ],
        "format": {"duration": "15", "format_name": "mov,mp4"},
    }
    monkeypatch.setattr(publishing, "_ffprobe", lambda *_: deepcopy(data))
    assert publishing._probe(Path("good.mp4"), "en") == 15
    with pytest.raises(ValueError, match="audio language"):
        publishing._probe(Path("wrong.mp4"), "de")
    data["streams"].append({"codec_type": "subtitle"})
    with pytest.raises(ValueError, match="exactly one"):
        publishing._probe(Path("subtitled.mp4"), "en")
