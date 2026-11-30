"""Generate the reproducible numeric scene plan, never the final narration."""
from __future__ import annotations

import argparse
import json
import math
import struct
from itertools import pairwise
from pathlib import Path

from owli_pipeline.robotics import (
    IRB2400_DH,
    cartesian,
    dh_fk,
    dh_frames,
    eye,
    ik,
    load_irb,
    mul,
    norm,
    orientation_error,
    position,
    ptp,
    rotation,
    smooth,
    sub,
    translated_pose,
    translation,
    validate_keyframes,
    validate_motion,
    workspace,
)
from owli_pipeline.robotics_geometry import Box, collision_boxes, placed_collision_boxes

ROOT = Path(__file__).resolve().parents[3]
MODEL = ROOT / "assets/models/abb-irb2400/abb-irb2400.urdf"
OUT = ROOT / "data/scene-assets/industrierobotik-grundlagen"
RATE = 30
# One explicitly illustrative tool offset, not a manufacturer's TCP specification.
TCP = .12
PIECE = Box((0., 0., 0.), (.075, .065, .044))
GRIPPER = {
    "mount": Box((0., 0., .015), (.055, .055, .030)),
    "body": Box((0., 0., .045), (.145, .065, .035)),
}
JAW_SIZE = (.015, .055, .08)
JAW_Z = .085

# Scene ID, duration seconds, heading, on-screen note.
SCENES = [
    ("intro", 45, "Von sechs Achsen zur Bewegung", "Wie wird aus einer Zielpose eine Roboterbewegung?"),
    ("axes", 85, "Sechs Drehgelenke", "A1 Basis · A2 Schulter · A3 Ellbogen · A4–A6 Handgelenk"),
    ("chain", 50, "Kinematische Kette", "Starre Glieder und Drehgelenke"),
    ("frames", 65, "Koordinatensysteme", "Basis · Gelenke · Werkzeug"),
    ("tcp", 55, "Position und Orientierung", "TCP: Werkzeugmittelpunkt"),
    ("workspace", 75, "Erreichbarer Arbeitsraum", "Numerische Stichprobe · ohne Kollisionsprüfung"),
    ("limits", 45, "Gelenkgrenzen und Erreichbarkeit", "Position erreichbar ≠ jede Orientierung erreichbar"),
    ("fk2r", 85, "Vorwärtskinematik: 2R", "x = L₁ cos q₁ + L₂ cos(q₁+q₂)"),
    ("fk6r", 95, "Vorwärtskinematik: 6R", "T₀,TCP = A₁ · … · A₆ · T₆,TCP"),
    ("ik2r", 70, "Inverse Kinematik", "Ein Zielpunkt, zwei Gelenkkonfigurationen (2R)"),
    ("ik6r", 65, "Von der Zielpose zu Gelenkwinkeln", "Numerische IK · Startwert und Gelenkgrenzen"),
    ("singularity", 45, "Singularitäten", "Rangverlust der Jacobi-Matrix"),
    ("dh", 105, "Denavit–Hartenberg", "Rz(θᵢ) · Tz(dᵢ) · Tx(aᵢ) · Rx(αᵢ)"),
    ("dhchain", 45, "DH- und URDF-Modell", "Gleiche TCP-Pose, unterschiedliche Zwischenframes"),
    ("ptp", 55, "PTP: Gelenkinterpolation", "Die TCP-Bahn ist nicht im Voraus geometrisch festgelegt"),
    ("lin", 55, "LIN: Gerade TCP-Bahn", "Kartesischer Sollpfad → inverse Kinematik"),
    ("circ", 55, "CIRC: Kreisbahn", "Start · Zwischenpunkt · Ziel"),
    ("trajectory", 15, "Bahn und Trajektorie", "Geometrischer Pfad + Zeitparametrisierung"),
    ("finale", 45, "Von der Aufgabe zur Bewegung", "Planung → IK → Trajektorie → Achsregelung"),
    ("outro", 15, "Industrierobotik · Grundlagen", "BSc Ingenieur-Informatik · Lehrentwurf"),
]


def station_boxes(stations):
    parts = {}
    for i, (x, y, z) in enumerate(stations, start=1):
        top = z - PIECE.size[2] / 2
        column = top - .018
        parts[f"station_{i}_column"] = Box((x, y, column / 2), (.18, .18, column))
        parts[f"station_{i}_plate"] = Box((x, y, top - .009), (.23, .23, .018))
    return parts


def pick_clearance(chain, poses, object_frames, jaws, stations, times):
    """Screen sampled geometry and known contacts with source-mesh bounds."""
    environment = {name: geom.transformed(eye()) for name, geom in stations.items()}
    mesh_bounds = collision_boxes(MODEL, chain)
    minima = {}

    def record(group, first, a, second, b, frame):
        gap = a.separation(b)
        if group not in minima or gap < minima[group]["gapM"]:
            minima[group] = {"pair": [first, second], "frame": frame, "gapM": gap}

    for frame, (q, piece_pose, opening) in enumerate(zip(poses, object_frames, jaws, strict=True)):
        pivots, tcp = chain.frames(q)
        tool0 = mul(tcp, translation([0., 0., -TCP]))
        links = placed_collision_boxes(chain, mesh_bounds, q, pivots)
        piece = PIECE.transformed(piece_pose)
        tool = {**GRIPPER, "jaw_left": Box((-opening, 0., JAW_Z), JAW_SIZE),
                "jaw_right": Box((opening, 0., JAW_Z), JAW_SIZE)}
        for name, body in links.items():
            for target, fixture in environment.items():
                record("linksToStations", name, body, target, fixture, frame)
            record("linksToPiece", name, body, "piece", piece, frame)
        for name, geom in tool.items():
            body = geom.transformed(tool0)
            for target, fixture in environment.items():
                record("toolToStations", name, body, target, fixture, frame)
            group = "intendedContacts" if name.startswith("jaw") else "gripperBodyToPiece"
            record(group, name, body, "piece", piece, frame)
        for name, fixture in environment.items():
            group = "intendedContacts" if name.endswith("plate") else "pieceToColumns"
            record(group, "piece", piece, name, fixture, frame)
    for group, result in minima.items():
        result["timeS"] = times[result["frame"]]
        if group == "intendedContacts":
            if result["gapM"] < -1e-5:
                raise ValueError(f"Pick-and-place contact penetrates by more than 10 µm: {result}")
        elif result["gapM"] <= 0:
            raise ValueError(f"Pick-and-place separation unconfirmed ({group}): {result}")
    return {"sampleCount": len(poses), "minima": minima}


def pick_and_place(chain, seed):
    """Illustrative geometric grasp, not contact dynamics/collision planning.

    Downward tool, piece centre at TCP, two 0.15 m lift segments and rotated transfer.
    The piece follows FK only between the grasp and release keyframes.
    """
    pick = [.78, -.18, 1.02]
    place = [.78, .18, 1.02]
    up_a, up_b = [*pick[:2], 1.17], [*place[:2], 1.17]
    yaw_a, yaw_b = -2.7, -1.65

    def pose(point, yaw):
        c, s = math.cos(yaw), math.sin(yaw)
        return [[c, s, 0, point[0]], [s, -c, 0, point[1]],
                [0, 0, -1, point[2]], [0, 0, 0, 1]]

    # Destination, yaw, duration in frames and desired half-opening of the jaws.
    phases = [
        ("Anfahren", pick, yaw_a, 60, .070),
        ("Greifen", pick, yaw_a, 30, .045),
        ("Anheben", up_a, yaw_a, 60, .045),
        ("Transfer und Drehung", up_b, yaw_b, 90, .045),
        ("Absenken", place, yaw_b, 60, .045),
        ("Lösen", place, yaw_b, 30, .070),
        ("Zurückziehen", up_b, yaw_b, 60, .070),
    ]
    targets, jaws = [pose(up_a, yaw_a)], [.070]
    previous, yaw = up_a, yaw_a
    steps = []
    for label, goal, angle, frames, opening in phases:
        steps.append([len(targets)-1, label])
        initial = jaws[-1]
        for frame in range(1, frames+1):
            u = smooth(frame/frames)
            point = [a+(b-a)*u for a, b in zip(previous, goal, strict=True)]
            targets.append(pose(point, yaw+(angle-yaw)*u))
            jaws.append(initial+(opening-initial)*u)
        previous, yaw = goal, angle
    poses = cartesian(chain, targets, seed)
    validate_motion(chain, poses, 1/RATE)
    for q, goal in zip(poses, targets, strict=True):
        pose = chain.fk(q)
        if (norm(sub(position(pose), position(goal))) > 3e-6
                or norm(orientation_error(pose, goal)) > 2e-5):
            raise ValueError("Pick-and-place pose error")
    steps.append([len(targets)-1, "Ablage abgeschlossen"])
    grasp, release = steps[2][0], steps[5][0]
    # Use the exact FK poses at attachment boundaries for continuity.
    attached = [chain.fk(q) for q in poses]
    held = [attached[max(grasp, min(release, i))] for i in range(len(poses))]
    return poses, {"objectFrames": held, "jawHalfOpening": jaws,
                   "stations": [pick, place], "graspFrame": grasp, "releaseFrame": release,
                   "steps": steps}


def motion_keyframes(chain, scenes, motions, cues=None, visual_review=None):
    """The exported GLB uses these exact float32 times, not the sampling rate."""
    result = {}
    for scene, seconds, *_ in scenes:
        if scene in {"fk2r", "ik2r", "dh", "outro"}:
            continue
        names = ("ptp", "lin", "circ") if scene == "trajectory" else (scene,)
        result[scene] = {}
        for name in names:
            poses = motions.get(name, motions["chain"])
            duration = seconds*.85 if scene == "axes" else min(seconds*.8, 24)
            if scene == "singularity" and (cues or {}).get(scene):
                duration = cues[scene][0]/1000
            # glTF animation inputs are float32. Validate that representation.
            axis_windows = (cues or {}).get("axes")
            if scene == "axes" and axis_windows:
                raw = [0.]
                for start, end in pairwise(axis_windows):
                    raw.extend((start + (end - start)*i/120)/1000 for i in range(120))
                raw.append(axis_windows[-1]/1000)
            elif visual_review and scene in {"fk6r", "tcp"}:
                start = visual_review[scene][9 if scene == "fk6r" else 0][0]/1000
                duration = min(9 if scene == "fk6r" else 11, seconds-start-.2)
                raw = [0., *[start+duration*i/(len(poses)-2) for i in range(len(poses)-1)]]
            else:
                raw = [duration*i/(len(poses)-1) for i in range(len(poses))]
            times = [struct.unpack("<f", struct.pack("<f", t))[0] for t in raw]
            validate_keyframes(chain, poses, times, f"{scene}/{name}")
            result[scene][name] = times
    return result


def make_plan(out=OUT, scenes=SCENES, point_count=3500, production=False, cues=None, visual_review=None, final_visual=False):
    cues = cues or {}
    chain = load_irb(MODEL, TCP)
    q0 = [0.25, -.25, .48, .2, .65, -.3]
    target = chain.fk(q0)
    p = position(target)
    count = 241
    us = [smooth(i/(count-1)) for i in range(count)]
    # Common endpoints 0.60 m apart, circle in XY; fixed orientation.
    # Wider movement exposes PTP curvature without distorting the geometry.
    radius = .30
    start = [p[0], p[1]-radius, p[2]]
    end = [p[0], p[1]+radius, p[2]]
    a = ik(chain, translated_pose(target, start), q0)
    b = ik(chain, translated_pose(target, end), q0)
    line_targets = [translated_pose(target, [x+(y-x)*u for x, y in zip(start, end, strict=True)])
                    for u in us]
    circle_targets = [translated_pose(target, [p[0]+radius*math.sin(math.pi*u),
                       p[1]-radius*math.cos(math.pi*u), p[2]]) for u in us]
    paths = {"ptp": ptp(a, b, count), "lin": cartesian(chain, line_targets, a),
             "circ": cartesian(chain, circle_targets, a)}
    for poses in paths.values():
        validate_motion(chain, poses, 1/RATE)
    for name, targets in (("lin", line_targets), ("circ", circle_targets)):
        for q, goal in zip(paths[name], targets, strict=True):
            pose = chain.fk(q)
            if (norm(sub(position(pose), position(goal))) > 3e-6
                    or norm(orientation_error(pose, goal)) > 2e-5):
                raise ValueError(f"{name} target pose error")
    for q in (q0, a, b, [0.]*6):
        actual, expected = chain.fk(q), dh_fk(q, TCP)
        if max(abs(x-y) for row, other in zip(actual, expected, strict=True)
               for x, y in zip(row, other, strict=True)) > 1e-8:
            raise ValueError("DH/URDF discrepancy")

    axes = [q0]
    # One isolated axis per 4 seconds; return to baseline between demonstrations.
    for i, j in enumerate(chain.joints):
        v = q0.copy()
        v[i] = min(j.upper, q0[i]+.55)
        axes.extend(ptp(q0, v, 61)[1:])
        axes.extend(ptp(v, q0, 61)[1:])
    validate_motion(chain, axes, 1/RATE)
    move = paths["lin"]
    # Pedagogic wrist singularity: q5=0, axes 4 and 6 parallel/coaxial in this URDF.
    singular = q0.copy()
    singular[4] = 0.
    motions = {"axes": axes, "singularity": ptp(q0, singular, 241),
               **paths}
    for name in ("intro", "finale", "ik6r", "fk6r", "chain", "frames", "tcp",
                 "limits", "dhchain", "trajectory"):
        motions[name] = move if name in ("intro", "finale", "ik6r", "fk6r", "trajectory") else [q0, q0]
    if production:
        arm = q0.copy()
        arm[2] += .42
        motions["chain"] = [q0] * 50 + ptp(q0, arm, 61) + ptp(arm, q0, 61)[1:]
        limit = [chain.joints[0].upper, *q0[1:]]
        motions["limits"] = ptp(q0, limit, 181)
    if "axes" in cues:
        motions["axes"].insert(0, q0)
    # Rotate the tool about a fixed TCP; the rotation is relative to world Z.
    rotated = translated_pose(mul(rotation([0, 0, 1], .30), target), p)
    q_rot = ik(chain, rotated, q0)
    # Interpolate desired orientation, not joint angles, to hold the TCP fixed.
    goals = [translated_pose(mul(rotation([0, 0, 1], .30*u), target), p) for u in us]
    motions["tcp"] = cartesian(chain, goals, q0)
    validate_motion(chain, motions["tcp"], 1/RATE)
    if visual_review:
        motions["tcp"].insert(0, q0)
    if norm(sub(q_rot, motions["tcp"][-1])) >= .01:
        raise ValueError("Unexpected IK branch change in TCP orientation example")
    pick_poses, pick_scene = pick_and_place(chain, q0)
    motions["intro"] = motions["finale"] = pick_poses
    # In the X–Y–X wrist, reverse q5 and shift q4/q6 by opposite half-turns.
    wrist_flip = [*q0[:3], q0[3] - math.pi, -q0[4], q0[5] + math.pi]
    flipped = chain.fk(wrist_flip)
    if not chain.valid(wrist_flip) or any(
        abs(a - b) > 1e-8 for row, other in zip(target, flipped, strict=True)
        for a, b in zip(row, other, strict=True)
    ):
        raise ValueError("Alternative wrist pose failed forward check")
    motions["ik6r"] = [q0, q0]
    if visual_review:
        q_elbow = q0.copy()
        q_elbow[2] += .35
        motions["fk6r"] = [q0, *ptp(q0, q_elbow, 121)]
    # Validate all actual scene timelines, including the three simultaneous robots.
    times = motion_keyframes(chain, scenes, motions, cues, visual_review)
    fixtures = station_boxes(pick_scene["stations"])
    pick_scene["geometry"] = {
        "stations": {name: vars(box) for name, box in fixtures.items()},
        "gripper": {name: vars(box) for name, box in GRIPPER.items()},
        "pieceSize": PIECE.size, "jawSize": JAW_SIZE, "jawZ": JAW_Z,
    }
    if "intro" in times:
        pick_scene["clearance"] = pick_clearance(
            chain, pick_poses, pick_scene["objectFrames"], pick_scene["jawHalfOpening"],
            fixtures, times["intro"]["intro"],
        )
    # The TCP offset, model and target frame are shared by all geometry.
    data = {"rate": RATE, "tcpOffset": TCP, "scenes": scenes,
            "motions": motions, "motionTimes": times, "pickScene": pick_scene,
            "wristAlternative": wrist_flip, "wristView": "split", "points": workspace(chain, point_count),
            "trails": {k: [position(chain.fk(q)) for q in v] for k, v in motions.items()},
            "comparison": {k: [position(chain.fk(q)) for q in v] for k, v in paths.items()}}
    if production:
        data.update(production=True, cues=cues, dhFrames=dh_frames(q0), tcpFrame=target)
    if visual_review:
        data["visualReview"] = visual_review
        data["dhParameters"] = {"thetaDeg": 35, "dM": .38, "aM": .65, "alphaDeg": 65}
        data["abbDHRow"] = IRB2400_DH[2]
        a, c, e, finish = (row[0] for row in visual_review["fk6r"][:4])
        data["fk6rFactorMs"] = [a, (a+c)//2, c, (c+e)//2, e, (e+finish)//2, finish]
    if final_visual:
        data.update(finalVisual=True, factorAccent="#ffc979")
    out.mkdir(parents=True, exist_ok=True)
    (out / "plan.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(out / "plan.json")
    return data


def read_timings(path):
    durations = json.loads(path.read_text(encoding="utf-8"))
    if set(durations) != {row[0] for row in SCENES}:
        raise ValueError("Timing map must contain exactly the scene IDs from SCENES")
    if any(type(ms) is not int or ms < 3000 for ms in durations.values()):
        raise ValueError("Scene durations must be integer milliseconds, at least 3 s")
    if sum(durations.values()) > 1_200_000:
        raise ValueError("Runtime exceeds 20 min")
    return [(id_, durations[id_]/1000, title, note) for id_, _, title, note in SCENES]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timings", type=Path, help="Reviewed scene durations in milliseconds")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    parser.add_argument("--production", action="store_true", help="Expanded production visualizations")
    parser.add_argument("--cues", type=Path, help="Aligned scene-relative choreography windows in milliseconds")
    parser.add_argument("--final-visual", action="store_true", help="Apply the final quality-pass graphics")
    parser.add_argument("--visual-review", type=Path, help="Approved WhisperX word alignment for visual review beats")
    args = parser.parse_args()
    if args.cues and not args.production:
        parser.error("--cues requires --production")
    cues = json.loads(args.cues.read_text(encoding="utf-8")) if args.cues else None
    scenes = read_timings(args.timings) if args.timings else SCENES
    visual_review = None
    if args.visual_review:
        if not (args.production and args.timings and args.cues):
            parser.error("--visual-review requires --production, --timings and --cues")
        from visual_review import align_visual_beats

        visual_review = align_visual_beats(scenes, json.loads(args.visual_review.read_text(encoding="utf-8")))
    if args.final_visual and not visual_review:
        parser.error("--final-visual requires --visual-review")
    make_plan(out=args.output_dir, scenes=scenes, production=args.production, cues=cues,
              visual_review=visual_review, final_visual=args.final_visual)
