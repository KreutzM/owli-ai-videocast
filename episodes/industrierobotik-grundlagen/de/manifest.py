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


def axis_readouts(duration_ms, times, poses):
    active_ms = round(times[-1]*1000)
    result = []
    for axis in range(6):
        begin, stop = round(active_ms*axis/6), round(active_ms*(axis + 1)/6)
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


def comparison_motion(plan, duration_ms):
    times = plan["motionTimes"]["trajectory"]
    timeline = times["ptp"]
    if any(times[name] != timeline for name in PATHS):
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


def build_manifest(rows, comparison=None, asset_dir=None, plan=None):
    asset_dir = asset_dir or f"data/scene-assets/{ID}"
    motion_times = (plan or {}).get("motionTimes", {})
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
                for i, name in enumerate(names):
                    a, b = round(ms*.85*i/6), round(ms*.85*(i+1)/6)
                    notes.append(annotation(name, a, b, y=9, width=45, style="label"))
                if "axes" in motion_times:
                    notes.extend(axis_readouts(ms, motion_times["axes"]["axes"], plan["motions"]["axes"]))
            if id_ == "dh":
                for i, name in enumerate(["1 · θᵢ um z drehen", "2 · dᵢ entlang z verschieben",
                                          "3 · aᵢ entlang x verschieben", "4 · αᵢ um x drehen",
                                          "Vier Operationen · eine Transformation"]):
                    notes.append(annotation(name, round(ms*i/5), round(ms*(i+1)/5),
                                            y=9, width=65, style="label"))
            if id_ == "fk2r":
                notes.append(annotation("y = L₁ sin q₁ + L₂ sin(q₁+q₂)", 0, ms, y=92))
            if id_ == "fk6r":
                notes.append(annotation("q → T(q)", 0, ms, y=9, width=25, style="label"))
            if id_ == "workspace":
                notes.append(annotation("3 500 Stichproben · TCP-Offset 0,12 m", 0, ms, y=9))
            if id_ == "singularity":
                notes.append(annotation("q₅ = 0: Achsen A4 und A6 koaxial", round(ms*.8), ms,
                                        y=9, width=70))
            if id_ == "trajectory":
                switch_ms = ms
                if comparison is not None:
                    scene["pathComparison"] = {**comparison}
                    if "trajectory" in motion_times:
                        motion = comparison_motion(plan, ms)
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
            scene["annotations"] = notes
        scenes.append(scene)
        start += ms
    if not 0 < start <= 1_200_000:
        raise ValueError("Invalid lecture duration")
    return {"version": 1, "id": ID, "language": "de", "title": TITLE, "durationMs": start,
                "audio": None, "burnCaptions": False, "reserveSubtitleSpace": False,
                "presentation": "editorial", "scenes": scenes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poc", action="store_true", help="75-second silent technical excerpt")
    parser.add_argument("--reference", action="store_true", help="Five-scene visual reference")
    parser.add_argument("--audio", help="Reviewed recording, repository-relative data/audio path")
    parser.add_argument("--captions", type=Path, help="Reviewed WhisperX caption JSON list")
    parser.add_argument("--output", type=Path)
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
        manifest.update(variant="review", audio=args.audio, captions=captions)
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
