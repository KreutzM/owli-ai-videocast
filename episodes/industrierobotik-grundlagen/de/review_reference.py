"""Render visual review motifs from the isolated manifest clock."""

import argparse
import json
import math
import struct
import subprocess
from array import array
from pathlib import Path

from owli_pipeline.render_provenance import sha256
from render_review import ROOT, ReviewRenderer

BASELINE = ROOT / "data/renders/industrierobotik-grundlagen/review-charon-2/Industrierobotik-Vorschau-Charon.mp4"
OUTPUT = ROOT / "data/renders/industrierobotik-grundlagen"
MOTIFS = {
    "01-einstieg": (8, 6, 11),
    "02-pose-tcp": (285, 282, 287),
    "03-fk2r": (440, 438, 443),
    "04-fk6r": (520, 517, 522),
    "05-singularitaet": (744, 741, 746),
    "06-dh": (805, 803, 808),
    "07-bahnvergleich": (1099, 1098, 1107),
    "08-finale": (1136, 1133, 1138),
}
CLIPS = {name: (start, end) for name, (_, start, end) in MOTIFS.items()} | {
    "09-fk2r-herleitung": (451, 466), "10-dh-schritte": (811, 830), "11-fk6r-gelenkbewegung": (578, 585),
    "12-tcp-schnitt": (243, 247),
}
DETAILS = {
    "tcp-harter-schnitt-vorher": 244 + 29/30, "tcp-harter-schnitt-nachher": 245,
    "fk2r-projektionen": 466, "fk2r-kontrolle": 479, "fk6r-tcp": 584,
    "singularitaet-jacobi": 762, "dh-rotation-theta": 813.5, "dh-translation-d": 818.5,
    "dh-translation-a": 823, "dh-rotation-alpha": 830, "dh-abb": 889,
    "bahnvergleich-diagramme": 1105.8, "finale-werkstueck": 1121,
}


FINAL_STILLS = {
    "04-fk6r": 520, "fk6r-tcp": 584, "05-singularitaet": 744, "singularitaet-jacobi": 762,
    "06-dh": 805, "dh-rotation-theta": 813.5, "dh-translation-d": 818.5,
    "dh-translation-a": 823, "dh-rotation-alpha": 830,
}
FINAL_CLIPS = {
    "01-6r-faktoren": (517, 526), "02-6r-werkzeug": (575, 583),
    "03-singularitaet": (741, 748), "04-dh-theta-d": (810, 821), "05-dh-a-alpha": (820, 832),
}


def still_arguments(seconds):
    return [f"--frame={round(seconds*30)}"]


def clip_arguments(start, end):
    return [f"--frames={start*30}-{end*30-1}", "--concurrency=5", "--codec=h264", "--audio-codec=aac"]


def run(command, **kwargs):
    return subprocess.run(command, check=True, **kwargs)


def comparison_sheet(renderer, output, motifs, final):
    files = []
    panels = []
    for i, (name, seconds) in enumerate(motifs.items()):
        before = output / f"{name}-vorher.png"
        after = output / f"{name}-nachher.png"
        if final:
            source = OUTPUT / "review-vq2" / f"{name}-nachher.png"
            renderer.prepare(before, {"baselineSha256": sha256(source)}, lambda target, p=source: target.write_bytes(p.read_bytes()))
        else:
            renderer.prepare(before, {"baselineSha256": sha256(BASELINE), "seconds": seconds},
                             lambda target, t=seconds: run(["ffmpeg", "-v", "error", "-n", "-ss", str(t), "-i",
                                                            str(BASELINE), "-frames:v", "1", "-update", "1", str(target)]))
        files += [before, after]
        heading = name[3:] if name[:2].isdigit() else name
        heading = heading.replace("-", " ").upper()
        for side, label in enumerate(("VORHER (1080p)" if final else "VORHER (720p)", "NACHHER (1080p)")):
            index = 2*i+side
            time = f"{int(seconds)//60:02d}-{seconds%60:04.1f}"
            panels.append(f"[{index}:v]scale=550:309,pad=550:346:0:37:color=0x102331,"
                          f"drawtext=text='{heading}  {time}  {label}':fontcolor=white:fontsize=19:x=16:y=9[p{index}]")
    args = [argument for item in files for argument in ("-i", str(item))]
    layout = "|".join(f"{562*(i%4)}_{358*(i//4)}" for i in range(len(files)))
    stack = "".join(f"[p{i}]" for i in range(len(files))) + f"xstack=inputs={len(files)}:layout={layout}:fill=0x07121b[out]"
    renderer.prepare(output / "Vorher-Nachher.jpg", {"stills": [sha256(file) for file in files]},
                     lambda target: run(["ffmpeg", "-v", "error", "-n", *args, "-filter_complex_threads", "2",
                                         "-filter_complex", ";".join([*panels, stack]), "-map", "[out]",
                                         "-frames:v", "1", "-q:v", "2", "-update", "1", str(target)]))


def clip_audio_match(source, clip, start, end, clip_start=0):
    rate = 8000

    def audio(path, offset):
        data = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", str(offset), "-i", str(path), "-t", str(end-start),
            "-vn", "-ar", str(rate), "-ac", "1", "-f", "s16le", "-",
        ])
        return array("h", data)

    expected, actual = audio(source, start), audio(clip, clip_start)
    width, radius = rate // 3, rate // 20
    windows = range(radius, min(len(expected), len(actual)) - width - radius, width // 2)
    at = max(windows, key=lambda offset: sum(abs(x) for x in expected[offset:offset+width]))
    reference = expected[at:at+width]
    energy = sum(x*x for x in reference)
    if energy < width * 16**2:
        if max(map(abs, actual)) >= 64:
            raise ValueError(f"Unexpected audio in a pause: {clip.name}")
        return {"pause": True}

    def correlation(offset):
        wave = actual[at+offset:at+offset+width]
        product = energy * sum(x*x for x in wave)
        return sum(x*y for x, y in zip(reference, wave, strict=True)) / math.sqrt(product) if product else -1.

    lag = max(range(-radius, radius+1), key=correlation)
    match = correlation(lag)
    if abs(lag) > rate * .005 or match < .95:
        raise ValueError(f"Reference clip narration mismatch: {clip.name} (lag {lag}, correlation {match:.4f})")
    return {"lagMs": lag * 1000 / rate, "correlation": round(match, 6)}


def verify(renderer, output, clips, stills):
    report = {"clips": {}, "framing": {}, "captionSamples": []}
    manifest = renderer.manifest
    snapshot = renderer.snapshot()
    if manifest["durationMs"] != 1170000 or manifest["burnCaptions"] or not manifest["reserveSubtitleSpace"]:
        raise ValueError("Invalid visual review or subtitle layout")
    subtitle = renderer.subtitle
    audio_source = renderer.audio
    for name, (start, end) in clips.items():
        file = output / f"{name}.mp4"
        renderer.verify(file, {"kind": "render", "arguments": clip_arguments(start, end)}, snapshot)
        probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(file)]))
        picture, audio = probe["streams"]
        if (picture["codec_name"], picture["width"], picture["height"], picture["avg_frame_rate"], int(picture["nb_frames"])) != (
                "h264", 1920, 1080, "30/1", (end - start) * 30) or audio["codec_name"] != "aac":
            raise ValueError(f"Unexpected reference clip streams: {name}")
        run(["ffmpeg", "-v", "error", "-xerror", "-i", str(file), "-f", "null", "-"])
        report["clips"][name] = {"sourceStartS": start, "sourceEndS": end, "frames": (end - start) * 30,
                                 "audioMatch": clip_audio_match(audio_source, file, start, end)}
    for scene in manifest["scenes"]:
        if scene["type"] != "model":
            continue
        content = (ROOT / "video/public" / scene["asset"]).read_bytes()
        size = struct.unpack_from("<I", content, 12)[0]
        exported = json.loads(content[20:20+size])
        panels = exported["scenes"][0].get("extras", {}).get("framing", [])
        if panels:
            if not all(max(panel["maxNdcX"], panel["maxNdcY"]) < .94 and panel["minDepth"] > .12 for panel in panels):
                raise ValueError(f"Projected model bounds outside teaching viewport: {scene['id']}")
            report["framing"][scene["id"]] = panels
    for name, seconds in stills.items():
        renderer.verify(output / f"{name}-nachher.png", {"kind": "still", "arguments": still_arguments(seconds)}, snapshot)
        cue = next((cue for cue in manifest["captions"]
                    if cue["startMs"] <= seconds*1000 < cue["endMs"] and "\n" in cue["text"]), None)
        if cue is None:
            continue
        file = output / f"{name}-nachher.png"
        for width, height in ((1920, 1080), (1280, 720)):
            scale = f"scale={width}:{height},format=yuv420p,setpts=PTS+{seconds}/TB"
            overlay = f"{scale},subtitles={subtitle}"
            base = ["ffmpeg", "-v", "error", "-i", str(file)]
            raw = ["-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
            uncaptioned, captioned = (subprocess.check_output([*base, "-vf", filters, *raw])
                                     for filters in (scale, overlay))
            boundary = width * int(height * .84)
            if uncaptioned[:boundary] != captioned[:boundary] or uncaptioned[boundary:] == captioned[boundary:]:
                raise ValueError(f"Caption not confined to the subtitle band: {name} ({height}p)")
            proof = output / f"{name}-srt-{height}p.png"
            renderer.prepare(proof, {"stillSha256": sha256(file), "width": width, "height": height, "seconds": seconds},
                             lambda target, args=base, filters=overlay: run([*args, "-vf", filters, "-frames:v", "1", "-update", "1", "-n", str(target)]))
            report["captionSamples"].append({"name": name, "sourceS": seconds, "height": height})
    renderer.prepare(output / "Referenzpruefung.json", {"report": report}, lambda target:
                     target.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "clips", "verify"))
    parser.add_argument("--variant", choices=("review-vq2", "review-final"), default="review-vq2")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    final = args.variant == "review-final"
    renderer = ReviewRenderer(args.variant)
    default_out = OUTPUT / args.variant
    output = (args.out or (default_out / "referenzen" if final else default_out)).resolve()
    clips = FINAL_CLIPS if final else CLIPS
    motifs = FINAL_STILLS if final else {key: value[0] for key, value in MOTIFS.items()}
    stills = motifs if final else (motifs | DETAILS)
    if args.mode == "clips":
        for name, (start, end) in clips.items():
            renderer.render(output / f"{name}.mp4", "render", clip_arguments(start, end))
    elif args.mode == "verify":
        verify(renderer, output, clips, stills)
    else:
        for name, seconds in stills.items():
            renderer.render(output / f"{name}-nachher.png", "still", still_arguments(seconds))
        comparison_sheet(renderer, output, motifs, final)


if __name__ == "__main__":
    main()
