"""Generate silent animatic or explicitly reviewed audio manifest from numeric scene plan."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from bisect import bisect_right
from itertools import pairwise
from pathlib import Path

from owli_pipeline.alignment import audio_duration
from owli_pipeline.validation import ROOT, load_episode, resolve_asset

ID = "industrierobotik-grundlagen"
ASSETS = ROOT / "data/scene-assets" / ID
TITLE = "Industrierobotik – Von sechs Achsen zur Bewegung"
REFERENCE = ("intro", "axes", "ik6r", "dh", "trajectory")
PATHS = ("ptp", "lin", "circ")


def annotation(text, start, end, x=4, y=86, width=92, style="note"):
    return {"text": text, "startMs": start, "endMs": end, "x": x, "y": y, "width": width, "style": style}


def axis_readouts(duration_ms, times, poses, boundaries=None):
    active_ms = round(times[-1]*1000)
    result = []
    limits = boundaries or [round(active_ms*axis/6) for axis in range(7)]
    for axis, (begin, stop) in enumerate(pairwise(limits)):
        for start in range(begin, stop, 250):
            end = min(start + 250, stop)
            i = min(bisect_right(times, start/1000) - 1, len(times) - 2)
            velocity = (poses[i + 1][axis] - poses[i][axis])/(times[i + 1] - times[i])
            angle = poses[i][axis] + velocity*(start/1000 - times[i])
            text = f"A{axis + 1} · {math.degrees(angle):+.1f}° · {math.degrees(velocity):+.1f} °/s"
            result.append(annotation(text.replace(".", ",").replace("-", "−"), start, end, y=92))
    if active_ms < duration_ms:
        result.append(annotation("q = (q₁, q₂, q₃, q₄, q₅, q₆)", active_ms, duration_ms, y=92))
    return result


def comparison_motion(plan, duration_ms, scene="trajectory"):
    times = plan["motionTimes"][scene]
    timeline = times["ptp" if scene == "trajectory" else scene]
    if scene == "trajectory" and any(times[name] != timeline for name in PATHS):
        raise ValueError("The comparison motions must share their exported clock")
    angle = {}
    velocity = {}
    for name in PATHS:
        q = [pose[0] for pose in plan["motions"][name]]
        angle[name] = [math.degrees(value) for value in q]
        velocity[name] = [
            math.degrees((b - a) / (end - start))
            for (a, b), (start, end) in zip(pairwise(q), pairwise(timeline), strict=True)
        ]
    return {
        "joint": "A1", "showFromMs": round(duration_ms * .4),
        "timesMs": [round(time * 1000) for time in timeline],
        "angleDeg": angle, "speedDegPerS": velocity,
    }


def wrist_readout(q):
    labels = ("q₄", "q₅", "q₆")
    return "   ·   ".join(
        f"{label} {math.degrees(value):+.1f}°".replace(".", ",").replace("-", "−")
        for label, value in zip(labels, q[3:], strict=True)
    )


def transform_product(left, factors, accent, intervals):
    return {"left": left, "factors": factors, "accent": accent, "highlights": [
        {"startMs": start, "endMs": end, "factor": index} for start, end, index in intervals
    ]}


def review_annotations(scene_id, scene, notes, plan, duration):
    beats = plan["visualReview"].get(scene_id, [])
    if scene_id == "fk2r":
        times = [row[0] for row in beats]
        example = times[6]
        scene["planarFK"] = {
            "lengths": [1., .7],
            "keyframes": [{"atMs": at, "qDeg": q} for at, q in (
                (0, [22, 38]), (times[0], [22, 38]), (times[1], [34, 30]),
                (times[2], [34, 49]), (times[5], [44, 35]), (example, [35, 55]),
                (times[7], [35, 55]), (duration-1, [35, 55]),
            )],
            "steps": dict(zip(("q1Ms", "q2Ms", "xMs", "yMs", "sumMs"),
                              (times[0], times[1], times[3], times[4], times[5]), strict=True)),
        }
        notes = notes[:1] + [annotation("Ebener 2R-Arm · Gliedlängen und Projektionen in Metern", 0, times[0])]
    elif scene_id == "fk6r":
        factors = ("A₁", "A₂", "A₃", "A₄", "A₅", "A₆")
        clock = plan["fk6rFactorMs"]
        notes = [notes[0], annotation("T₀,TCP  =  A₁ · A₂ · A₃ · A₄ · A₅ · A₆ · T₆,TCP", 0, duration,
                                      y=8, style="formula")]
        notes.extend(annotation(f"Aktiver Faktor · {factor}", first, last, y=13)
                     for factor, (first, last) in zip(factors, pairwise(clock), strict=True))
        notes.append(annotation("Fester Werkzeugfaktor · T₆,TCP", beats[8][0], beats[9][0], y=13))
        beats = [[beats[3][0], beats[3][1]], *beats[4:]]
        notes.append(annotation("A₁ bis A₆ · relative Übergänge der Modellkette", 0, beats[0][0]))
        if plan.get("finalVisual"):
            notes = [notes[0], notes[-1]]
            scene["transformProduct"] = transform_product("T₀,TCP", [*factors, "T₆,TCP"], plan["factorAccent"], [
                *((a, b, i) for i, (a, b) in enumerate(pairwise(clock))),
                (beats[5][0], beats[6][0], 6),
                (beats[6][0], beats[7][0], 2),
            ])
    elif scene_id == "dh":
        params = plan["dhParameters"]
        given = [f"θ = {params['thetaDeg']}°", f"d = {params['dM']:.2f} m",
                 f"a = {params['aM']:.2f} m", f"α = {params['alphaDeg']}°"]
        notes = [notes[0], annotation("Generisches Beispiel · vorheriger Frame als Ghost", 0, duration),
                 annotation("Aᵢ = Rz(θᵢ) · Tz(dᵢ) · Tx(aᵢ) · Rx(αᵢ)", 0, duration, y=8, style="formula")]
        clock = [*plan["cues"]["dh"], beats[7][0]]
        notes.extend(annotation(value.replace(".", ","), first, last, x=76, width=20, y=21, style="formula")
                     for value, (first, last) in zip(given, pairwise(clock), strict=True))
        if plan.get("finalVisual"):
            clock = [*plan["cues"]["dh"], beats[9][0]]
            notes = [notes[0], annotation("Vorheriger Frame gestrichelt · transformierter Frame durchgezogen",
                                         clock[0], clock[-1])]
            beats = [[at, text.split(" · ", 1)[-1] if at in clock[:-1] else text] for at, text in beats]
            scene["transformProduct"] = transform_product("Aᵢ", ["Rz(θᵢ)", "Tz(dᵢ)", "Tx(aᵢ)", "Rx(αᵢ)"],
                                                          plan["factorAccent"],
                                                          ((a, b, i) for i, (a, b) in enumerate(pairwise(clock))))
    elif scene_id == "dhchain":
        offset, d, a, alpha = plan["abbDHRow"]
        label = f"ABB, klassische DH-Zeile 3 · θ-Offset {math.degrees(offset):.0f}° · d {d:g} m · a {a:g} m · α {math.degrees(alpha):.0f}°"
        notes.append(annotation(label.replace(".", ",").replace("-90", "−90"), 0, round(duration*.61), y=9))
    elif scene_id == "tcp":
        notes.append(annotation("Detail · Werkzeug und TCP", 0, duration, x=66, width=30, y=9))
    elif scene_id == "singularity":
        notes.append(annotation("Detail · Handgelenk", 0, duration, x=66, width=30, y=9))
    if beats:
        y = 93 if scene_id in {"singularity", "dh"} else 86
        if y == 86:
            if scene_id == "finale":
                notes[1] = annotation("Greifaufgabe · von der Zielpose zur Bewegung", 0, beats[0][0])
            elif scene_id not in {"fk2r", "fk6r"} and notes[1]["y"] == 86:
                notes[1] = {**notes[1], "endMs": beats[0][0]}
        notes.extend(annotation(label, first, last, y=y)
                     for (first, label), (last, _) in pairwise([*beats, [duration, ""]]))
    return notes


def build_manifest(rows, comparison=None, asset_dir=None, plan=None):
    asset_dir = asset_dir or f"data/scene-assets/{ID}"
    motion_times = (plan or {}).get("motionTimes", {})
    production = (plan or {}).get("production", False)
    cues = (plan or {}).get("cues", {})
    scenes = []
    start = 0
    for id_, seconds, heading, note in rows:
        ms = round(seconds*1000)
        scene = {"id": id_, "type": "model" if id_ != "outro" else "title",
                     "startMs": start, "endMs": start+ms, "heading": heading, "subheading": note}
        if id_ != "outro":
            scene.update(asset=f"{asset_dir}/{id_}.glb", layout="teaching",
                         modelPlayback={"startMs": 0, "endMs": ms-1})
            notes = [annotation(heading, 0, ms, y=2, style="label"), annotation(note, 0, ms)]
            if id_ == "axes":
                names = ["A1 – Basis", "A2 – Schulter", "A3 – Ellbogen",
                         "A4 – Unterarm", "A5 – Handgelenk", "A6 – Flansch"]
                boundaries = cues.get("axes") or [round(ms*.85*i/6) for i in range(7)]
                for name, (a, b) in zip(names, pairwise(boundaries), strict=True):
                    notes.append(annotation(name, a, b, y=9, width=45, style="label"))
                if "axes" in motion_times:
                    notes.extend(axis_readouts(ms, motion_times["axes"]["axes"],
                                              plan["motions"]["axes"], boundaries))
            if id_ == "dh":
                steps = ["1 · θᵢ um z drehen", "2 · dᵢ entlang z verschieben",
                         "3 · aᵢ entlang x verschieben", "4 · αᵢ um x drehen"]
                if dh_clock := cues.get("dh"):
                    boundaries = [0, *dh_clock, ms]
                    steps = ["Basis und bewegtes Bezugssystem", *steps]
                else:
                    boundaries = [round(ms*i/5) for i in range(6)]
                    steps.append("Vier Operationen · eine Transformation")
                for name, (a, b) in zip(steps, pairwise(boundaries), strict=True):
                    notes.append(annotation(name, a, b, y=9, width=65, style="label"))
            if id_ == "fk2r":
                notes.append(annotation("y = L₁ sin q₁ + L₂ sin(q₁+q₂)", 0, ms, y=92))
            if id_ == "fk6r":
                notes.append(annotation("q → T(q)", 0, ms, y=9, width=25, style="label"))
            if id_ == "workspace":
                notes.append(annotation("3 500 Stichproben · TCP-Offset 0,12 m", 0, ms, y=9))
            if id_ == "singularity":
                cue = cues.get("singularity", [round(ms*.8)])[0]
                notes.append(annotation("q₅ = 0 · Achsen A4 und A6 koaxial", cue, ms,
                                        y=9, width=70))
            if id_ == "trajectory":
                switch_ms = ms
                if comparison is not None:
                    scene["pathComparison"] = {**comparison}
                    if "trajectory" in motion_times:
                        motion = comparison_motion(plan, ms)
                        motion["showFromMs"] = cues.get("trajectory", [motion["showFromMs"]])[0]
                        scene["pathComparison"]["motion"] = motion
                        switch_ms = motion["showFromMs"]
                notes.append(annotation("Gleiche Start- und Zielpose · gleiche räumliche Skala",
                                        0, switch_ms, y=9))
                if switch_ms < ms:
                    notes.append(annotation("Achse A1 · gleiche Zeitskala und gleiche Werteachse je Größe",
                                            switch_ms, ms, y=9))
            if id_ in ("intro", "finale"):
                notes.append(annotation("Geometrische Greifanimation · keine Kontaktsimulation",
                                        0, ms, y=92))
                steps = (plan or {}).get("pickScene", {}).get("steps")
                if steps and id_ in motion_times:
                    notes.append(annotation("Nahansicht der Stationen", 0, ms, x=66, y=9, width=30))
                    times = motion_times[id_][id_]
                    edges = [(round(times[frame]*1000), label) for frame, label in steps]
                    for (a, label), (b, _) in pairwise([*edges, (ms, "")]):
                        notes.append(annotation(label, a, b, y=9, width=45, style="label"))
            if id_ == "ik6r":
                if plan and plan.get("wristView") == "split":
                    notes.extend([
                        annotation("Konfiguration A", 0, ms, y=9, width=43, style="label"),
                        annotation("Konfiguration B", 0, ms, x=51, y=9, width=43, style="label"),
                        annotation(wrist_readout(plan["motions"]["ik6r"][0]), 0, ms, y=92, width=43),
                        annotation(wrist_readout(plan["wristAlternative"]), 0, ms, x=51, y=92, width=45),
                    ])
                    notes[1] = annotation("Gleiche TCP-Position und -Orientierung", 0, ms)
                else:
                    notes.append(annotation("Eine TCP-Pose · zwei Gelenkkonfigurationen",
                                            round(ms*.27), ms, y=9, style="label"))
            if production:
                if id_ in PATHS and comparison is not None:
                    motion = comparison_motion(plan, ms, id_)
                    motion["showFromMs"] = round(ms*.44) if id_ == "lin" else ms
                    scene["pathComparison"] = {**comparison, "only": id_, "motion": motion}
                    note = {
                        "ptp": "Gelenkwinkel interpolieren · Werkzeugbahn durch Vorwärtskinematik",
                        "lin": "Werkzeugposition auf der Geraden · Orientierung bleibt konstant",
                        "circ": "Drei Punkte bestimmen den Kreisbogen · Radius 0,30 m",
                    }[id_]
                    notes.append(annotation(note, 0, ms, y=9))
                if id_ == "tcp":
                    a = cues.get("tcp", [round(ms*.52)])[0]
                    notes.extend([
                        annotation("Abstand vom Flansch-Frame zum TCP · 0,12 m", 0, a, y=9),
                        annotation("T =", a, ms, y=10.9, width=4),
                        annotation("⎡ R  p ⎤\n⎣ 0ᵀ 1 ⎦", a, ms, x=8, y=8, width=17),
                        annotation("R beschreibt die Orientierung · p beschreibt die Position", a, ms, y=92),
                    ])
                if id_ == "limits":
                    notes.append(annotation("A1 laut Modell · −180° bis +180°", 0, ms, y=9))
                if id_ == "ik2r":
                    notes.append(annotation("Erreichbare Radien · 0,30 m bis 1,70 m", round(ms*.45), ms, y=9))
                if id_ == "finale":
                    a = cues.get("finale", [round(ms*.55)])[0]
                    notes[1] = annotation("Zielpose → Bahnplanung → IK → Gelenksollwerte → Achsregelung", a, ms)
            if (plan or {}).get("visualReview"):
                notes = review_annotations(id_, scene, notes, plan, ms)
            scene["annotations"] = notes
        elif production:
            scene["subheading"] = "BSc Ingenieur-Informatik · Technische Hochschule Mittelhessen"
            scene["annotations"] = [
                annotation("ABB IRB 2400 · ROS-Industrial-Modell · Apache 2.0", 0, ms, y=80)
            ]
        scenes.append(scene)
        start += ms
    if not 0 < start <= 1_200_000:
        raise ValueError("Invalid lecture duration")
    return {"version": 1, "id": ID, "language": "de", "title": TITLE, "durationMs": start,
                "audio": None, "burnCaptions": False, "reserveSubtitleSpace": production,
                "presentation": "editorial", "scenes": scenes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poc", action="store_true", help="75-second silent technical excerpt")
    parser.add_argument("--reference", action="store_true", help="Five-scene visual reference")
    parser.add_argument("--audio", help="Reviewed recording, repository-relative data/audio path")
    parser.add_argument("--captions", type=Path, help="Reviewed WhisperX caption JSON list")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--variant", default="review", help="Isolated audio review variant")
    parser.add_argument("--assets-dir", type=Path, help="Local scene-assets directory containing plan and GLBs")
    args = parser.parse_args()
    if (args.poc and args.reference) or ((args.poc or args.reference) and (args.audio or args.captions)):
        parser.error("Choose one silent visual preview or the audio review")
    if bool(args.audio) != bool(args.captions):
        parser.error("Reviewed audio and captions are required together")
    source = (args.assets_dir or ASSETS).resolve()
    if not source.is_relative_to((ROOT/"data/scene-assets").resolve()):
        parser.error("--assets-dir must be under data/scene-assets")
    plan = json.loads((source/"plan.json").read_text(encoding="utf-8"))
    manifest = build_manifest(plan["scenes"], plan["comparison"], source.relative_to(ROOT).as_posix(), plan)
    if args.poc or args.reference:
        by_id = {s["id"]: s for s in manifest["scenes"]}
        selection = ([(id_, by_id[id_]["endMs"]-by_id[id_]["startMs"]) for id_ in REFERENCE]
                     if args.reference else [
                         ("intro", 15000), ("axes", 20000), ("frames", 10000),
                         ("workspace", 10000), ("fk2r", 10000), ("lin", 10000),
                     ])
        if args.reference and not 60000 <= sum(ms for _, ms in selection) <= 90000:
            parser.error("Use reference preview timings (60 to 90 s total)")
        scenes = []
        start = 0
        for id_, ms in selection:
            s = dict(by_id[id_])
            if s["endMs"]-s["startMs"] < ms:
                raise ValueError("PoC excerpt exceeds source clip")
            s.update(startMs=start, endMs=start+ms, modelPlayback={"startMs": 0, "endMs": ms-1})
            s["annotations"] = [dict(a, endMs=min(a["endMs"], ms)) for a in s["annotations"]
                                if a["startMs"] < ms]
            scenes.append(s)
            start += ms
        manifest.update(variant="referenz" if args.reference else "poc", scenes=scenes, durationMs=start)
    elif args.audio:
        audio = resolve_asset(args.audio)
        if not audio.is_relative_to(ROOT/"data/audio"):
            raise ValueError("Audio must be under data/audio")
        if abs(audio_duration(audio)-manifest["durationMs"]) > 33:
            raise ValueError("Use reviewed scene timings matching the actual recording")
        captions = json.loads(args.captions.read_text(encoding="utf-8"))
        if not isinstance(captions, list) or not captions:
            raise ValueError("Reviewed caption list required")
        if any(a["endMs"] > b["startMs"] for a, b in pairwise(captions)):
            raise ValueError("Overlapping caption cues")
        manifest.update(variant=args.variant, audio=args.audio, captions=captions)
        print("Audio SHA-256:", hashlib.sha256(audio.read_bytes()).hexdigest())
    else:
        manifest["variant"] = "animatic"
    for scene in manifest["scenes"]:
        if scene.get("asset"):
            resolve_asset(scene["asset"])
    output = args.output or source/f'episode-{manifest["variant"]}.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    load_episode(output)
    print(output)


if __name__ == "__main__":
    main()
