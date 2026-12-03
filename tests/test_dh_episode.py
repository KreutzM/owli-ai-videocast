import json
import math
import runpy
from itertools import pairwise
from pathlib import Path

import pytest
from owli_pipeline.robotics import (
    cross,
    dh_frames,
    direction,
    dot,
    eye,
    load_irb,
    mul,
    norm,
    position,
    rotation,
    sub,
)
from owli_pipeline.transforms import compose, rigid_inverse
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


def unit(v):
    return [x/norm(v) for x in v]


def on_line(point, start, axis):
    return norm(cross(sub(point, start), axis)) < 1e-9


def check_case(step, expected):
    assert step["title"] == expected
    first, second, normal = step["segments"]
    u, v = unit(sub(first["to"], first["from"])), unit(sub(second["to"], second["from"]))
    delta = sub(second["from"], first["from"])
    parallel = norm(cross(u, v)) < 1e-9
    distance = norm(cross(delta, u)) if parallel else abs(dot(delta, unit(cross(u, v))))
    assert parallel == (expected in ("Parallel", "Koaxial"))
    assert distance == pytest.approx(.65 if expected in ("Parallel", "Windschief") else 0, abs=1e-9)
    p, o = normal["from"], normal["to"]
    assert on_line(p, first["from"], u)
    assert on_line(o, second["from"], v)
    n = sub(o, p)
    assert dot(n, u) == pytest.approx(0, abs=1e-9)
    assert dot(n, v) == pytest.approx(0, abs=1e-9)
    frame = step["frames"][1]["transform"]
    assert o == pytest.approx(position(frame), abs=1e-9)
    assert v == pytest.approx(direction(frame, [0, 0, 1]), abs=1e-9)
    x = direction(frame, [1, 0, 0])
    assert dot(x, u) == pytest.approx(0, abs=1e-9)
    assert dot(x, v) == pytest.approx(0, abs=1e-9)
    if distance:
        assert unit(n) == pytest.approx(x, abs=1e-9)
    elif expected == "Schneidend":
        assert x == pytest.approx(unit(cross(u, v)), abs=1e-9)


@pytest.mark.parametrize("i,case", tuple(enumerate(("Parallel", "Schneidend", "Windschief", "Koaxial"))))
def test_rendered_dh_cases(i, case):
    steps = runpy.run_path(str(EP / "plan.py"))["board_steps"]()["dh-cases"]
    s = steps[i]
    check_case(s, case)
    s["segments"][2]["from"][0] += .2
    with pytest.raises(AssertionError):
        check_case(s, case)


def test_intersecting_axes_reject_wrong_title_and_normal():
    step = runpy.run_path(str(EP / "plan.py"))["board_steps"]()["dh-cases"][1]
    check_case(step, "Schneidend")

    step["title"] = "Koaxial"
    with pytest.raises(AssertionError):
        check_case(step, "Schneidend")
    step["title"] = "Schneidend"

    frame = step["frames"][1]
    frame["transform"] = mul(frame["transform"], rotation([0, 0, 1], math.pi / 2))
    with pytest.raises(AssertionError):
        check_case(step, "Schneidend")


def test_axis_shift_and_rotation():
    s = runpy.run_path(str(EP / "plan.py"))["board_steps"]()["dh-cases"][0]
    for key in ("from", "to"):
        s["segments"][0][key][2] += .3
    check_case(s, "Parallel")
    s["segments"][1]["to"][0] += .2
    with pytest.raises(AssertionError):
        check_case(s, "Parallel")


@pytest.mark.parametrize("q", [[0.]*6, [math.pi/2, 0, 0, 0, 0, 0], [.25, -.25, .48, .2, .65, -.3]])
def test_abb_directed_axes_and_tool(q):
    model = EP.parents[2] / "assets/models/abb-irb2400/abb-irb2400.urdf"
    chain = load_irb(model)
    pivots, tool0 = chain.frames(q)
    frames = [eye(), *dh_frames(q)]
    for i, (pivot, joint) in enumerate(zip(pivots, chain.joints, strict=True)):
        z = direction(frames[i], [0, 0, 1])
        assert z == pytest.approx(direction(pivot, unit(joint.axis)), abs=1e-9)
        assert on_line(position(pivot), position(frames[i]), z)
    fixed = compose(rigid_inverse(frames[-1]), tool0)
    expected = [[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    for actual, row in zip(fixed, expected, strict=True):
        assert actual == pytest.approx(row, abs=1e-9)
    tcp = load_irb(model, .12).fk(q)
    offset = mul(rigid_inverse(tool0), tcp)
    expected[0][0] = expected[1][1] = 1
    expected[2][3] = .12
    for actual, row in zip(offset, expected, strict=True):
        assert actual == pytest.approx(row, abs=1e-9)


def test_cad_reference_clock(tmp_path):
    module = runpy.run_path(str(EP / "plan.py"))
    root = EP.parents[2]
    manifest, plan = module["cad_reference"](root / "data/scene-assets/test-dh-cad")
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert load_episode(path) == manifest
    step = manifest["scenes"][0]["mathBoard"]["steps"][0]
    motion = step["rotationMotion"]
    chain = load_irb(root / "assets/models/abb-irb2400/abb-irb2400.urdf", .12)
    for t in (0., .5, 2., 4., 6., 8., 10., 14.):
        q = math.pi/2 * min(1., t/8)
        actual = mul(rotation([0, 0, 1], q), motion["base"])
        for row, expected in zip(actual, chain.fk([q, 0, 0, 0, 0, 0]), strict=True):
            assert row == pytest.approx(expected, abs=1e-8)
    assert plan["motionTimes"]["dh-cad-reference"]["dh-cad-reference"] == [0., 4., 8.]
    motion["endMs"] = 15001
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid math board motion"):
        load_episode(path)


@pytest.mark.parametrize("change", ["row", "column", "clock", "symbolic", "shape"])
def test_product_study_validates_operands_and_clock(tmp_path, change):
    manifest = runpy.run_path(str(EP / "plan.py"))["product_study"]()
    step, result = manifest["scenes"][0]["mathBoard"]["steps"]
    dot = step["dotProduct"]
    left, right = [matrix["rows"] for matrix in step["matrices"]]
    terms = [v * r[dot["column"]] for v, r in zip(left[dot["row"]], right, strict=True)]
    assert terms == pytest.approx([0.175, 0.525, 0, 0.5])
    assert sum(terms) == pytest.approx(result["matrices"][0]["rows"][1][3])
    target = tmp_path / "manifest.json"
    target.write_text(json.dumps(manifest), encoding="utf-8")
    assert load_episode(target) == manifest
    if change == "row":
        dot["row"] = 4
    elif change == "column":
        dot["column"] = 4
    elif change == "clock":
        dot["termTimesMs"][-1] = result["atMs"]
    elif change == "symbolic":
        left[1][0] = "sθ"
    else:
        right.pop()
    target.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid math board dot product"):
        load_episode(target)


@pytest.mark.parametrize("change", ["camera", "foot", "clock", "base"])
def test_demonstrator_rejects_invalid_motion(tmp_path, change):
    module = runpy.run_path(str(EP / "plan.py"))
    root = EP.parents[2]
    data, plan = module["build_demonstrator"](root / "data/scene-assets/test-dh-demo")
    assert data == module["build_demonstrator"](root / "data/scene-assets/test-dh-demo")[0]
    assert data["durationMs"] == 75_000
    assert [(s["startMs"], s["endMs"]) for s in data["scenes"]] == [
        (0, 15_000), (15_000, 35_000), (35_000, 55_000), (55_000, 75_000),
    ]
    assert plan["mathCad"]["panel"] == data["scenes"][-1]["mathBoard"]["cadPanel"]
    path = tmp_path / "demo.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert load_episode(path) == data
    probe = data["scenes"][0]["mathBoard"]["steps"][0]["motionView"]
    if change == "camera":
        probe["camera"]["right"] = probe["camera"]["up"]
    elif change == "foot":
        construction = data["scenes"][1]["mathBoard"]["steps"][0]["motionView"]
        construction["to"][1][1] += .2
    elif change == "clock":
        probe["endMs"] = 4500
    else:
        probe["primitive"]["base"][0][0] = -1
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="math board|determinant"):
        load_episode(path)


def test_full_production_keeps_cad_board_and_narration_clock_together(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(EP))
    build = runpy.run_path(str(EP / "production.py"))["build"]
    assets = EP.parents[2] / "data/scene-assets/test-dh-production"
    manifest, plan = build(assets, anchors={"abb-check": {"11000": 8400, "29000": 30_900}})
    assert manifest["durationMs"] == 1_140_000
    assert len(manifest["scenes"]) == 18
    assert all(a["endMs"] == b["startMs"] for a, b in pairwise(manifest["scenes"]))
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    assert load_episode(path) == manifest
    abb = next(s for s in manifest["scenes"] if s["id"] == "abb-check")
    motion = abb["mathBoard"]["steps"][1]
    times = plan["motionTimes"]["abb-check"]["abb-check"]
    assert motion["atMs"] == 8400 == times[1]*1000
    assert motion["rotationMotion"]["endMs"] == times[2]*1000
    assert times[3] == pytest.approx(30.9)
    assert len(plan["mathCadScenes"]) == 5


@pytest.mark.parametrize("scene_id, step_index, target, total", [
    ("planar-table", 0, 30, None),
    ("planar-table", 2, 60, "q₁ + q₂"),
    ("planar-product", 4, 60, "q₁ + q₂"),
])
def test_final_motion_uses_data_driven_current_and_target(monkeypatch, scene_id, step_index, target, total):
    monkeypatch.syspath_prepend(str(EP))
    build = runpy.run_path(str(EP / "production.py"))["build"]
    manifest, _ = build(EP.parents[2] / "data/scene-assets/test-dh-final")
    scene = next(s for s in manifest["scenes"] if s["id"] == scene_id)
    step = scene["mathBoard"]["steps"][step_index]
    view = step["motionView"]
    assert view["showTarget"]
    assert math.degrees(view["primitive"]["amount"]) == pytest.approx(target)
    assert view.get("planarAngleLabel") == total
    assert view["postCallout"] == "left"
    assert f"= {target}°" not in step["detail"]


def test_dynamic_normal_caption_distinguishes_candidate_and_solution(monkeypatch):
    monkeypatch.syspath_prepend(str(EP))
    build = runpy.run_path(str(EP / "production.py"))["build"]
    manifest, _ = build(EP.parents[2] / "data/scene-assets/test-dh-final")
    scene = next(s for s in manifest["scenes"] if s["id"] == "dh-frames")
    construction = scene["mathBoard"]["steps"][1]
    assert "Variation" in construction["detail"]
    assert "kürzeste" in construction["motionView"]["solutionDetail"]
    cases = next(s for s in manifest["scenes"] if s["id"] == "dh-cases")
    coaxial = cases["mathBoard"]["steps"][4]["motionView"]
    assert coaxial["to"][0] == coaxial["to"][1]
    assert "solutionDetail" not in coaxial
