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


def test_annotation_timing_is_relative_to_its_scene(tmp_path):
    episode = load_episode(ROOT / "episodes/example/de/episode.json")
    scene = episode["scenes"][1]
    duration = scene["endMs"] - scene["startMs"]
    annotation = {"text": "Optische Achse", "startMs": 0, "endMs": duration, "x": 12, "y": 42}
    scene["annotations"] = [annotation]
    path = tmp_path / "annotation.json"
    path.write_text(json.dumps(episode), encoding="utf-8")
    assert load_episode(path)["scenes"][1]["annotations"] == [annotation]

    annotation["endMs"] = duration + 1
    path.write_text(json.dumps(episode), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid annotation timing"):
        load_episode(path)


def test_model_playback_can_hold_a_pose_but_cannot_run_backwards(tmp_path):
    episode = load_episode(ROOT / "episodes/example/de/episode.json")
    scene = episode["scenes"][0]
    scene.update(type="model", asset="data/scene-assets/example.glb")
    scene["modelPlayback"] = {"startMs": 2300, "endMs": 2300}
    path = tmp_path / "model-playback.json"
    path.write_text(json.dumps(episode), encoding="utf-8")
    assert load_episode(path)["scenes"][0]["modelPlayback"]["startMs"] == 2300
    scene["modelPlayback"]["endMs"] = 2200
    path.write_text(json.dumps(episode), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid model playback"):
        load_episode(path)
