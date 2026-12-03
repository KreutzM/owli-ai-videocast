"""Validate manifest structure, timelines and source assets."""

from __future__ import annotations

import json
import math
from itertools import pairwise
from pathlib import Path

from jsonschema import Draft202012Validator

from .robotics import cross, norm, sub
from .robotics import dot as scalar_product
from .transforms import validate_rigid

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas" / "episode.schema.json"


def validate_board_motion(view: dict, segments: list, start: int, limit: int, scene_id: str) -> None:
    camera = view["camera"]
    right, up = camera["right"], camera["up"]
    if (not start < view["endMs"] <= limit
            or not all(math.isfinite(v) for v in (*right, *up, *camera["center"], camera["pixelsPerUnit"]))
            or abs(scalar_product(right, right) - 1) > 1e-8
            or abs(scalar_product(up, up) - 1) > 1e-8
            or abs(scalar_product(right, up)) > 1e-8):
        raise ValueError("Invalid math board motion view: " + scene_id)
    if view["type"] == "construction":
        if len(segments) != 2 or not all(math.isfinite(v) for p in (*view["from"], *view["to"]) for v in p):
            raise ValueError("Invalid math board construction: " + scene_id)
        normal = sub(view["to"][1], view["to"][0])
        for line, a, b in zip(segments, view["from"], view["to"], strict=True):
            direction = sub(line["to"], line["from"])
            length = norm(direction)
            if (not math.isfinite(length) or length < 1e-8
                    or any(norm(cross(sub(p, line["from"]), direction)) > 1e-8 * length for p in (a, b))
                    or abs(scalar_product(normal, direction)) > 1e-8 * length):
                raise ValueError("Invalid math board construction geometry: " + scene_id)
    else:
        primitive = view["primitive"]
        validate_rigid(primitive["base"])
        if "post" in primitive:
            validate_rigid(primitive["post"])
        if "postCallout" in view and "post" not in primitive:
            raise ValueError("Board link callout requires a post-transform: " + scene_id)
        if "planarAngleLabel" in view:
            transforms = (primitive["base"], primitive.get("post", primitive["base"]))
            if (primitive["kind"] != "rotate" or primitive["axis"] != 2
                    or any(max(abs(t[2][0]), abs(t[2][1]), abs(t[2][2] - 1)) > 1e-8 for t in transforms)):
                raise ValueError("Board planar angle requires rotation about +z: " + scene_id)
        probe = view.get("probe", {})
        if (not math.isfinite(primitive["amount"])
                or not all(math.isfinite(v) for v in probe.get("vector", []))
                or (probe.get("fixed") and probe["w"] != 1)):
            raise ValueError("Nonfinite math board primitive: " + scene_id)


def load_episode(path: Path) -> dict:
    """Read and validate a versioned editorial manifest."""
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(data), key=str)
    if errors:
        raise ValueError("Invalid episode schema: " + "; ".join(error.message for error in errors))

    duration = data["durationMs"]
    seen: set[str] = set()
    for scene in data["scenes"]:
        if scene["id"] in seen:
            raise ValueError("Duplicate scene id: " + scene["id"])
        seen.add(scene["id"])
        if scene["endMs"] <= scene["startMs"]:
            raise ValueError("Scene has non-positive duration: " + scene["id"])
        if scene["endMs"] > duration:
            raise ValueError("Scene exceeds episode duration: " + scene["id"])
        playback = scene.get("modelPlayback")
        if playback is not None and (scene["type"] != "model" or playback["startMs"] > playback["endMs"]):
            raise ValueError("Invalid model playback: " + scene["id"])
        for annotation in scene.get("annotations", []):
            if not annotation["startMs"] < annotation["endMs"] <= scene["endMs"] - scene["startMs"]:
                raise ValueError("Invalid annotation timing: " + scene["id"])
            if annotation.get("width", 0) + annotation["x"] > 100:
                raise ValueError("Annotation exceeds scene width: " + scene["id"])
        if board := scene.get("mathBoard"):
            if "cadPanel" in board and scene["type"] != "model":
                raise ValueError("Math board CAD panel requires a model: " + scene["id"])
            steps = board["steps"]
            times = [step["atMs"] for step in steps]
            if (times[0] != 0 or times[-1] >= scene["endMs"] - scene["startMs"]
                    or any(a >= b for a, b in pairwise(times))):
                raise ValueError("Invalid math board clock: " + scene["id"])
            for i, step in enumerate(steps):
                limit = times[i+1] if i+1 < len(times) else scene["endMs"] - scene["startMs"]
                if view := step.get("motionView"):
                    if scene["type"] != "title" or "rotationMotion" in step or "dotProduct" in step:
                        raise ValueError("Incompatible math board motion view: " + scene["id"])
                    validate_board_motion(view, step["segments"], step["atMs"], limit, scene["id"])
                if comparison := step.get("comparisonView"):
                    if not view or view["type"] != "rigid" or comparison["type"] != "rigid":
                        raise ValueError("Comparison requires two rigid views: " + scene["id"])
                    validate_board_motion(comparison, step["segments"], step["atMs"], limit, scene["id"])
                for highlight in step.get("cellHighlights", []):
                    matrices = step["matrices"]
                    if highlight["matrix"] >= len(matrices):
                        raise ValueError("Invalid highlighted matrix: " + scene["id"])
                    rows = matrices[highlight["matrix"]]["rows"]
                    if highlight.get("row", 0) >= len(rows) or highlight.get("column", 0) >= len(rows[0]):
                        raise ValueError("Invalid highlighted cell: " + scene["id"])
                if motion := step.get("rotationMotion"):
                    validate_rigid(motion["base"])
                    if (not step["atMs"] < motion["endMs"] <= limit
                            or not math.isfinite(motion["angleRad"])):
                        raise ValueError("Invalid math board motion: " + scene["id"])
                for matrix in step["matrices"]:
                    if (len({len(row) for row in matrix["rows"]}) != 1
                            or ("headers" in matrix and len(matrix["headers"]) != len(matrix["rows"][0]))
                            or any(isinstance(v, (int, float)) and (not math.isfinite(v) or abs(v) > 9999)
                                   for row in matrix["rows"] for v in row)):
                        raise ValueError("Ragged math board matrix: " + scene["id"])
                if dot := step.get("dotProduct"):
                    operands = step["matrices"]
                    term_times = dot["termTimesMs"]
                    if (len(operands) != 2 or "rotationMotion" in step
                            or any("headers" in m or any(isinstance(v, str) for row in m["rows"] for v in row)
                                   for m in operands)
                            or dot["row"] >= len(operands[0]["rows"])
                            or dot["column"] >= len(operands[1]["rows"][0])
                            or not len(operands[0]["rows"][0]) == len(operands[1]["rows"]) == len(term_times)
                            or not step["atMs"] <= term_times[0] <= term_times[-1] < limit
                            or any(a >= b for a, b in pairwise(term_times))):
                        raise ValueError("Invalid math board dot product: " + scene["id"])
                for frame in step["frames"]:
                    validate_rigid(frame["transform"])
                for segment in step["segments"]:
                    if not all(math.isfinite(x) for x in (*segment["from"], *segment["to"])):
                        raise ValueError("Nonfinite math board segment: " + scene["id"])
        if product := scene.get("transformProduct"):
            end = 0
            for beat in product["highlights"]:
                if (not end <= beat["startMs"] < beat["endMs"] <= scene["endMs"] - scene["startMs"]
                        or beat["factor"] >= len(product["factors"])):
                    raise ValueError("Invalid transform product highlights: " + scene["id"])
                end = beat["endMs"]
        if diagram := scene.get("planarFK"):
            keyframes = diagram["keyframes"]
            times = [keyframe["atMs"] for keyframe in keyframes]
            steps = [diagram["steps"][key] for key in ("q1Ms", "q2Ms", "xMs", "yMs", "sumMs")]
            span = scene["endMs"] - scene["startMs"]
            if (scene.get("layout") != "teaching" or scene["type"] != "model"
                    or times[0] != 0 or times[-1] >= span or steps[-1] >= span
                    or any(a >= b for sequence in (times, steps) for a, b in pairwise(sequence))
                    or not all(math.isfinite(value) for value in (
                        *diagram["lengths"], *(q for frame in keyframes for q in frame["qDeg"])
                    ))):
                raise ValueError("Invalid planar FK geometry or clock: " + scene["id"])
        paths = scene.get("pathComparison", {})
        if motion := paths.get("motion"):
            times = motion["timesMs"]
            if times[0] != 0 or any(a >= b for a, b in pairwise(times)):
                raise ValueError("Invalid motion comparison clock: " + scene["id"])
            for name in ("ptp", "lin", "circ"):
                angles = motion["angleDeg"][name]
                speeds = motion["speedDegPerS"][name]
                if (len(paths[name]) != len(times) or len(angles) != len(times)
                        or len(speeds) != len(times) - 1
                        or not all(math.isfinite(value) for value in (*angles, *speeds))):
                    raise ValueError("Invalid motion comparison samples: " + scene["id"])
    for caption in data.get("captions", []):
        if caption["endMs"] <= caption["startMs"]:
            raise ValueError("Caption has non-positive duration")
        if caption["endMs"] > duration:
            raise ValueError("Caption exceeds episode duration")
    return data


def resolve_asset(relative: str) -> Path:
    """Limit source files to explicit safe project subtrees."""
    clean = relative.replace("\\", "/")
    if clean.startswith("/") or ".." in Path(clean).parts:
        raise ValueError("Unsafe source path: " + relative)
    candidate = (ROOT / clean).resolve()
    approved_roots = [(ROOT / "assets" / "approved").resolve(), (ROOT / "data" / "audio").resolve()]
    if candidate.suffix in {".glb", ".svg"}:
        approved_roots.append((ROOT / "data/scene-assets").resolve())
    if not any(candidate.is_relative_to(folder) for folder in approved_roots):
        raise ValueError("Assets must live in assets/approved/ or data/audio/: " + relative)
    if not candidate.is_file():
        raise FileNotFoundError(candidate)
    return candidate
