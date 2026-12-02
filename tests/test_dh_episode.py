import json
import runpy
from itertools import pairwise
from pathlib import Path

import pytest
from owli_pipeline.validation import load_episode

EP = Path(__file__).resolve().parents[1] / "episodes/industrierobotik-denavit-hartenberg/de"


@pytest.mark.parametrize("reference,duration", [(False, 1_140_000), (True, 75_000)])
def test_dh_animatic(tmp_path, reference, duration):
    plan = runpy.run_path(str(EP / "plan.py"))
    build = plan["build_manifest"]
    manifest = build(reference)
    assert manifest == build(reference)
    assert manifest["durationMs"] == duration
    assert manifest["scenes"][0]["startMs"] == 0
    assert manifest["scenes"][-1]["endMs"] == duration
    assert all(a["endMs"] == b["startMs"] for a,b in pairwise(manifest["scenes"]))
    target = tmp_path / "manifest.json"
    target.write_text(json.dumps(manifest), encoding="utf-8")
    assert load_episode(target) == manifest
    manifest["scenes"][0]["mathBoard"]["steps"][0]["atMs"] = 1
    target.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid math board clock"):
        load_episode(target)
