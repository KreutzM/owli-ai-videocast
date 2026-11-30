import json
import math
import runpy
import sys
from pathlib import Path

import pytest
from owli_pipeline import cli, validation
from owli_pipeline.robotics import (
    eye,
    load_irb,
    norm,
    rotation,
    sub,
    translation,
    validate_keyframes,
)
from owli_pipeline.robotics_geometry import Box, collision_boxes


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
    assert norm(sub(a, b)) == pytest.approx(.60, abs=3e-6)
    # The actual PTP XY projection differs from LIN by > 40 mm (not an invented curve).
    assert max(abs(p[0]-a[0]) for p in plan["comparison"]["ptp"]) > .04
    assert max(abs(p[0]-a[0]) for p in plan["comparison"]["lin"]) < 3e-6
    chain = load_irb(module["MODEL"], module["TCP"])
    for scene, motions in plan["motionTimes"].items():
        for name, times in motions.items():
            validate_keyframes(chain, plan["motions"].get(name, plan["motions"]["chain"]), times,
                               f"{scene}/{name}")
    # The comparison must use its own 15 s scene duration, not 55 s path-scene durations.
    assert plan["motionTimes"]["trajectory"]["ptp"][-1] == pytest.approx(12)
    assert plan["motionTimes"]["ptp"]["ptp"][-1] == pytest.approx(24)
    short = [(id_, 3 if id_ == "axes" else seconds, heading, note)
             for id_, seconds, heading, note in plan["scenes"]]
    with pytest.raises(ValueError, match=r"axes/axes: joint_1.*rad/s.*increase scene duration"):
        module["motion_keyframes"](chain, short, plan["motions"])
    # A shorter but feasible axes timeline must still be accepted.
    safe = [(id_, 12 if id_ == "axes" else seconds, heading, note)
            for id_, seconds, heading, note in plan["scenes"]]
    assert module["motion_keyframes"](chain, safe, plan["motions"])["axes"]["axes"][-1] == (
        pytest.approx(10.2)
    )
    # The spoken switches determine actual GLB keyframes. The first duplicate is a stationary hold.
    windows = [3000, 6500, 12400, 19000, 24500, 30000, 38600]
    scheduled = {**plan["motions"], "axes": [plan["motions"]["axes"][0], *plan["motions"]["axes"]]}
    clock = module["motion_keyframes"](chain, plan["scenes"], scheduled, {"axes": windows})["axes"]["axes"]
    assert clock[0] == 0
    assert [round(clock[1 + i*120]*1000) for i in range(7)] == windows
    for name in ("circ", "ptp"):
        assert norm(sub(a, plan["comparison"][name][0])) < 3e-6
        assert norm(sub(b, plan["comparison"][name][-1])) < 3e-6
    center = [(x+y)/2 for x, y in zip(a, b, strict=True)]
    assert all(abs(p[2] - center[2]) < 3e-6 for p in plan["comparison"]["circ"])
    assert all(abs(norm(sub(p, center)) - .30) < 3e-6 for p in plan["comparison"]["circ"])
    pick = plan["pickScene"]
    assert len(pick["objectFrames"]) == len(plan["motions"]["intro"])
    assert pick["objectFrames"][0] == pick["objectFrames"][90]
    assert pick["objectFrames"][-1] == pick["objectFrames"][300]
    assert pick["objectFrames"][90] != pick["objectFrames"][300]
    assert pick["jawHalfOpening"][0] > pick["jawHalfOpening"][90]
    assert pick["jawHalfOpening"][-1] > pick["jawHalfOpening"][300]
    assert pick["clearance"]["sampleCount"] == 391
    minima = pick["clearance"]["minima"]
    assert minima["linksToStations"]["gapM"] > .12
    assert minima["toolToStations"]["gapM"] == pytest.approx(.017, abs=3e-6)
    assert minima["intendedContacts"]["gapM"] == pytest.approx(0, abs=1e-5)
    alternative = plan["wristAlternative"]
    assert chain.valid(alternative)
    for row, expected in zip(chain.fk(alternative), chain.fk(plan["motions"]["ik6r"][0]), strict=True):
        assert row == pytest.approx(expected, abs=1e-8)
    manifest = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                  / "episodes/industrierobotik-grundlagen/de/manifest.py"))
    data = manifest["build_manifest"](plan["scenes"], plan["comparison"], plan=plan)
    comparison = next(s["pathComparison"] for s in data["scenes"] if s["id"] == "trajectory")
    motion = comparison["motion"]
    assert motion["timesMs"] == list(range(0, 12_001, 50))
    assert motion["showFromMs"] == 6000
    for method in ("ptp", "lin", "circ"):
        times = plan["motionTimes"]["trajectory"][method]
        poses = plan["motions"][method]
        i = 120
        assert motion["angleDeg"][method][i] == pytest.approx(math.degrees(poses[i][0]))
        assert motion["speedDegPerS"][method][i] == pytest.approx(
            math.degrees((poses[i + 1][0] - poses[i][0]) / (times[i + 1] - times[i]))
        )
    review = tmp_path / "manifest.json"
    review.write_text(json.dumps(data), encoding="utf-8")
    assert validation.load_episode(review) == data
    motion["timesMs"][2] = motion["timesMs"][1]
    review.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid motion comparison clock"):
        validation.load_episode(review)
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
    assert all(a["y"] < 18 or a["y"] >= 84
               for scene in data["scenes"] for a in scene.get("annotations", []))


def test_collision_model_and_oriented_box_separation():
    model = Path(__file__).resolve().parents[1] / "assets/models/abb-irb2400/abb-irb2400.urdf"
    assert len(collision_boxes(model, load_irb(model))) == 7
    small = Box((0., 0., 0.), (2., 1., 1.))
    anchor = small.transformed(eye())
    quarter_turn = rotation([0, 0, 1], 1.5707963267948966)
    quarter_turn[0][3] = 2.
    assert anchor.separation(small.transformed(quarter_turn)) == pytest.approx(.5)
    assert anchor.separation(small.transformed(translation([2., 0., 0.]))) == pytest.approx(0)
    assert anchor.separation(small.transformed(translation([1.5, 0., 0.]))) < 0


def test_keyframe_velocity_uses_individual_intervals():
    module = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/plan.py"))
    chain = load_irb(module["MODEL"])
    poses = [[0.]*6, [.1, 0, 0, 0, 0, 0], [.2, 0, 0, 0, 0, 0]]
    validate_keyframes(chain, poses, [0., .1, .2])
    with pytest.raises(ValueError, match="joint_1"):
        validate_keyframes(chain, poses, [0., .1, .101])
    with pytest.raises(ValueError, match="non-increasing"):
        validate_keyframes(chain, poses, [0., .1, .1])


def test_review_prepare_cannot_overwrite_final(tmp_path, monkeypatch):
    """Run the actual manifest CLI and actual staging on isolated files."""
    module = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/manifest.py"))
    root = tmp_path
    assets = root / "data/scene-assets/industrierobotik-grundlagen"
    audio = root / "data/audio"
    assets.mkdir(parents=True)
    audio.mkdir(parents=True)
    (assets/"intro.glb").write_bytes(b"final-model")
    (audio/"final.wav").write_bytes(b"final-audio")
    (audio/"review.wav").write_bytes(b"review-audio")
    rows = [["intro", 3, "Intro", "Note"]]
    (assets/"plan.json").write_text(json.dumps({"scenes": rows, "comparison": {}}))
    # No ffprobe dependency in the unit test: staging, paths and SRT are real.
    monkeypatch.setattr(cli, "ROOT", root)
    monkeypatch.setattr(validation, "ROOT", root)
    monkeypatch.setattr(cli, "audio_duration", lambda _: 3000)
    globals_ = module["main"].__globals__
    monkeypatch.setitem(globals_, "ROOT", root)
    monkeypatch.setitem(globals_, "ASSETS", assets)
    monkeypatch.setitem(globals_, "audio_duration", lambda _: 3000)
    final_captions = [{"startMs": 0, "endMs": 1000, "text": "Final"}]
    review_captions = [{"startMs": 0, "endMs": 2000, "text": "Review"}]
    final = module["build_manifest"](rows)
    final.update(audio="data/audio/final.wav", captions=final_captions)
    final_manifest = assets/"final.json"
    final_manifest.write_text(json.dumps(final))
    final_props = cli.prepare(final_manifest)
    slug = "industrierobotik-grundlagen-de"
    final_files = [final_props, root/f"data/captions/{slug}.srt",
                   root/f"video/public/generated/{slug}/audio.wav",
                   root/f"video/public/generated/{slug}/intro.glb"]
    original = {p: p.read_bytes() for p in final_files}
    # Replacing source GLB and using another audio/captions must not alter staged final.
    (assets/"intro.glb").write_bytes(b"review-model")
    captions = root/"review-captions.json"
    captions.write_text(json.dumps(review_captions))
    monkeypatch.setattr(sys, "argv", ["manifest.py", "--audio", "data/audio/review.wav",
                                    "--captions", str(captions)])
    module["main"]()
    review = assets/"episode-review.json"
    assert validation.load_episode(review)["variant"] == "review"
    review_props = cli.prepare(review)
    assert review_props.name == f"{slug}.review.json"
    assert (root/f"data/captions/{slug}.review.srt").read_text().find("Review") >= 0
    assert (root/f"video/public/generated/{slug}.review/audio.wav").read_bytes() == b"review-audio"
    assert (root/f"video/public/generated/{slug}.review/intro.glb").read_bytes() == b"review-model"
    assert {p: p.read_bytes() for p in final_files} == original


def test_planar_fk_review_clocks(tmp_path):
    review = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/visual_review.py"))
    beats = review["BEATS"]["fk2r"]
    words = [{"text": token, "startMs": (i + 1) * 1000 + k * 50}
             for i, (phrase, _) in enumerate(beats) for k, token in enumerate(phrase.split())]
    aligned = review["align_visual_beats"]([("fk2r", 9, "", "")], words)
    assert [time for time, _ in aligned["fk2r"]] == list(range(1000, 9000, 1000))
    with pytest.raises(ValueError, match="Missing aligned visual beat"):
        review["align_visual_beats"]([("fk2r", 9, "", "")], words[1:])
    module = runpy.run_path(str(Path(__file__).resolve().parents[1]
                                / "episodes/industrierobotik-grundlagen/de/manifest.py"))
    manifest = module["build_manifest"]([("fk2r", 9, "2R", "Vorwärtskinematik")],
                                        plan={"production": True, "visualReview": aligned})
    target = tmp_path / "planar.json"
    target.write_text(json.dumps(manifest), encoding="utf-8")
    diagram = validation.load_episode(target)["scenes"][0]["planarFK"]
    assert diagram["lengths"] == [1, .7]
    assert diagram["keyframes"][-1]["qDeg"] == [35, 55]
    manifest["scenes"][0]["planarFK"]["steps"]["yMs"] = 1
    target.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid planar FK geometry or clock"):
        validation.load_episode(target)
