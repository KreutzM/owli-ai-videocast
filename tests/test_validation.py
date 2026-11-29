import json

import pytest
from owli_pipeline.subtitles import _srt_time, write_srt
from owli_pipeline.validation import ROOT, load_episode, resolve_asset


def test_demo_is_valid():
    episode = load_episode(ROOT / "episodes/example/de/episode.json")
    assert episode["durationMs"] == 15000
    assert len(episode["scenes"]) == 3


def test_scene_beyond_duration_is_invalid(tmp_path):
    episode = load_episode(ROOT / "episodes/example/de/episode.json")
    episode["scenes"][0]["endMs"] = 99999
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(episode), encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds"):
        load_episode(path)


def test_traversal_rejected():
    with pytest.raises(ValueError, match="Unsafe"):
        resolve_asset("../secrets.txt")


def test_srt_format(tmp_path):
    path = tmp_path / "subtitles.srt"
    write_srt([{"startMs": 1234, "endMs": 2890, "text": "Hallo Welt"}], path)
    assert "00:00:01,234 --> 00:00:02,890" in path.read_text(encoding="utf-8")
    assert _srt_time(3_661_001) == "01:01:01,001"


def test_negative_scene_duration_is_invalid(tmp_path):
    episode = load_episode(ROOT / "episodes/example/de/episode.json")
    episode["scenes"][1]["endMs"] = episode["scenes"][1]["startMs"]
    path = tmp_path / "invalid-scene.json"
    path.write_text(json.dumps(episode), encoding="utf-8")
    with pytest.raises(ValueError, match="non-positive"):
        load_episode(path)
