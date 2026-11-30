"""Generate silent animatic or explicitly reviewed audio manifest from numeric scene plan."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from owli_pipeline.alignment import audio_duration
from owli_pipeline.validation import ROOT, load_episode, resolve_asset

ID = "industrierobotik-grundlagen"
ASSETS = ROOT / "data/scene-assets" / ID
TITLE = "Industrierobotik – Von sechs Achsen zur Bewegung"


def annotation(text, start, end, x=4, y=86, width=92, style="note"):
    return dict(text=text, startMs=start, endMs=end, x=x, y=y, width=width, style=style)


def build_manifest(rows, comparison=None, asset_dir=None):
    asset_dir = asset_dir or f"data/scene-assets/{ID}"
    scenes = []
    start = 0
    for id_, seconds, heading, note in rows:
        ms = round(seconds*1000)
        scene = dict(id=id_, type="model" if id_ != "outro" else "title",
                     startMs=start, endMs=start+ms, heading=heading, subheading=note)
        if id_ != "outro":
            scene.update(asset=f"{asset_dir}/{id_}.glb", layout="teaching",
                         modelPlayback=dict(startMs=0, endMs=ms-1))
            notes = [annotation(heading, 0, ms, y=2, style="label"), annotation(note, 0, ms)]
            if id_ == "axes":
                names = ["A1 – Basis", "A2 – Schulter", "A3 – Ellbogen",
                         "A4 – Unterarm", "A5 – Handgelenk", "A6 – Flansch"]
                for i, name in enumerate(names):
                    a, b = round(ms*.85*i/6), round(ms*.85*(i+1)/6)
                    notes.append(annotation(name, a, b, y=9, width=45, style="label"))
            if id_ == "dh":
                for i, name in enumerate(["θᵢ: Rz", "dᵢ: Tz", "aᵢ: Tx", "αᵢ: Rx"]):
                    notes.append(annotation(name, round(ms*i/5), round(ms*(i+1)/5),
                                            y=9, width=40, style="label"))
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
                if comparison is not None:
                    scene["pathComparison"] = comparison
                notes.append(annotation("Gleiche Start- und Zielpose · gleiche räumliche Skala",
                                        0, ms, y=9))
            if id_ in ("intro", "finale"):
                notes.append(annotation("Geometrische Greifanimation · keine Kontaktsimulation",
                                        0, ms, y=66))
            scene["annotations"] = notes
        scenes.append(scene)
        start += ms
    if not 0 < start <= 1_200_000:
        raise ValueError("Invalid lecture duration")
    return dict(version=1, id=ID, language="de", title=TITLE, durationMs=start,
                audio=None, burnCaptions=False, reserveSubtitleSpace=False,
                presentation="editorial", scenes=scenes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poc", action="store_true", help="75-second silent technical excerpt")
    parser.add_argument("--audio", help="Reviewed recording, repository-relative data/audio path")
    parser.add_argument("--captions", type=Path, help="Reviewed WhisperX caption JSON list")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--assets-dir", type=Path, help="Local scene-assets directory containing plan and GLBs")
    args = parser.parse_args()
    if args.poc and (args.audio or args.captions):
        parser.error("PoC is deliberately silent")
    if bool(args.audio) != bool(args.captions):
        parser.error("Reviewed audio and captions are required together")
    source = (args.assets_dir or ASSETS).resolve()
    if not source.is_relative_to((ROOT/"data/scene-assets").resolve()):
        parser.error("--assets-dir must be under data/scene-assets")
    plan = json.loads((source/"plan.json").read_text(encoding="utf-8"))
    manifest = build_manifest(plan["scenes"], plan["comparison"], source.relative_to(ROOT).as_posix())
    if args.poc:
        by_id = {s["id"]: s for s in manifest["scenes"]}
        scenes = []
        start = 0
        for id_, duration in [("intro", 15), ("axes", 20), ("frames", 10), ("workspace", 10),
                              ("fk2r", 10), ("lin", 10)]:
            s = dict(by_id[id_])
            ms = duration*1000
            if s["endMs"]-s["startMs"] < ms:
                raise ValueError("PoC excerpt exceeds source clip")
            s.update(startMs=start, endMs=start+ms, modelPlayback=dict(startMs=0, endMs=ms-1))
            s["annotations"] = [dict(a, endMs=min(a["endMs"], ms)) for a in s["annotations"]
                                if a["startMs"] < ms]
            scenes.append(s)
            start += ms
        manifest.update(variant="poc", scenes=scenes, durationMs=start)
    elif args.audio:
        audio = resolve_asset(args.audio)
        if not audio.is_relative_to(ROOT/"data/audio"):
            raise ValueError("Audio must be under data/audio")
        if abs(audio_duration(audio)-manifest["durationMs"]) > 33:
            raise ValueError("Use reviewed scene timings matching the actual recording")
        captions = json.loads(args.captions.read_text(encoding="utf-8"))
        if not isinstance(captions, list) or not captions:
            raise ValueError("Reviewed caption list required")
        if any(a["endMs"] > b["startMs"] for a, b in zip(captions, captions[1:])):
            raise ValueError("Overlapping caption cues")
        manifest.update(variant="review", audio=args.audio, captions=captions)
        print("Audio SHA-256:", hashlib.sha256(audio.read_bytes()).hexdigest())
    else:
        manifest["variant"] = "animatic"
    for scene in manifest["scenes"]:
        if scene.get("asset"):
            resolve_asset(scene["asset"])
    output = args.output or source/("episode-poc.json" if args.poc else
                                   "episode-review.json" if args.audio else "episode-animatic.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    load_episode(output)
    print(output)


if __name__ == "__main__":
    main()
