import runpy
from pathlib import Path

from owli_pipeline.robotics import norm, sub


def test_numeric_teaching_plan(tmp_path):
    module = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/plan.py"))
    plan = module["make_plan"](out=tmp_path, point_count=20)
    assert sum(row[1] for row in plan["scenes"]) == 1170
    assert len(plan["scenes"]) == 20
    assert len(plan["points"]) == 20
    for name in ("lin", "circ", "ptp"):
        assert len(plan["comparison"][name]) == 241
    a, b = plan["comparison"]["lin"][0], plan["comparison"]["lin"][-1]
    for name in ("circ", "ptp"):
        assert norm(sub(a, plan["comparison"][name][0])) < 3e-6
        assert norm(sub(b, plan["comparison"][name][-1])) < 3e-6
    pick = plan["pickScene"]
    assert len(pick["objectFrames"]) == len(plan["motions"]["intro"])
    assert pick["objectFrames"][0] == pick["objectFrames"][90]
    assert pick["objectFrames"][-1] == pick["objectFrames"][300]
    assert pick["objectFrames"][90] != pick["objectFrames"][300]
    assert pick["jawHalfOpening"][0] > pick["jawHalfOpening"][90]
    assert pick["jawHalfOpening"][-1] > pick["jawHalfOpening"][300]
    origin = plan["trails"]["tcp"][0]
    assert max(norm(sub(p, origin)) for p in plan["trails"]["tcp"]) < 3e-6


def test_manifest_contract():
    module = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/manifest.py"))
    plan = runpy.run_path(str(Path(__file__).resolve().parents[1]
                              / "episodes/industrierobotik-grundlagen/de/plan.py"))
    data = module["build_manifest"](plan["SCENES"])
    assert data["durationMs"] == 1170000
    assert data["audio"] is None
    assert data["scenes"][0]["startMs"] == 0
    assert data["scenes"][-1]["endMs"] == data["durationMs"]
    assert all(a["endMs"] == b["startMs"] for a,b in zip(data["scenes"],data["scenes"][1:]))
