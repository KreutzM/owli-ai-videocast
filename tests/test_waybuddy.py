from owli_pipeline.validation import ROOT, load_episode, resolve_asset


def test_waybuddy_storyboard_covers_audio_and_references_existing_diagrams():
    episode = load_episode(ROOT / "episodes/02-entstehung-von-waybuddy/de/episode.json")
    boundary = 0
    for scene in episode["scenes"]:
        assert scene["startMs"] == boundary
        boundary = scene["endMs"]
        if scene["type"] == "diagram":
            assert resolve_asset(scene["asset"]).suffix == ".svg"
    assert boundary == episode["durationMs"]
