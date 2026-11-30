"""Render visual review motifs from the isolated manifest clock."""

import argparse
import json
import math
import os
import shutil
import struct
import subprocess
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROPS = ROOT / "data/manifests/industrierobotik-grundlagen-de.review-vq2.json"
BASELINE = ROOT / "data/renders/industrierobotik-grundlagen/review-charon-2/Industrierobotik-Vorschau-Charon.mp4"
OUTPUT = ROOT / "data/renders/industrierobotik-grundlagen/review-vq2"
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


def run(command, **kwargs):
    return subprocess.run(command, check=True, **kwargs)


def remotion(kind, destination, timing):
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE") or shutil.which("chromium")
    cli = ["node_modules/.bin/remotion", kind, "src/index.ts", "OwliPodcast", str(destination),
           f"--props={PROPS}", "--gl=swangle", "--log=error"]
    if browser:
        cli.append(f"--browser-executable={browser}")
    run([*cli, *timing], cwd=ROOT / "video")


def still(output, name, seconds):
    file = output / f"{name}-nachher.png"
    if not file.exists():
        remotion("still", file, [f"--frame={round(seconds*30)}"])


def comparison_sheet(output):
    files = []
    for name, (seconds, _, _) in MOTIFS.items():
        before = output / f"{name}-vorher.png"
        after = output / f"{name}-nachher.png"
        if not before.exists():
            run(["ffmpeg", "-v", "error", "-n", "-ss", str(seconds), "-i", str(BASELINE),
                 "-frames:v", "1", "-update", "1", str(before)])
        files += [before, after]
    args = [argument for item in files for argument in ("-i", str(item))]
    panels = []
    for i, (name, (seconds, _, _)) in enumerate(MOTIFS.items()):
        heading = name[3:].replace("-", " ").upper()
        for side, label in enumerate(("VORHER (720p)", "NACHHER (1080p)")):
            index = 2*i+side
            time = f"{int(seconds)//60:02d}-{seconds%60:04.1f}"
            panels.append(f"[{index}:v]scale=550:309,pad=550:346:0:37:color=0x102331,"
                          f"drawtext=text='{heading}  {time}  {label}':fontcolor=white:fontsize=19:x=16:y=9[p{index}]")
    layout = "|".join(f"{562*(i%4)}_{358*(i//4)}" for i in range(len(files)))
    stack = "".join(f"[p{i}]" for i in range(len(files))) + f"xstack=inputs={len(files)}:layout={layout}:fill=0x07121b[out]"
    run(["ffmpeg", "-v", "error", "-n", *args, "-filter_complex_threads", "2", "-filter_complex", ";".join([*panels, stack]),
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", "-update", "1", str(output / "Vorher-Nachher.jpg")])


def clip_audio_match(source, clip, start, end):
    rate = 8000

    def audio(path, offset):
        data = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", str(offset), "-i", str(path), "-t", str(end-start),
            "-vn", "-ar", str(rate), "-ac", "1", "-f", "s16le", "-",
        ])
        return array("h", data)

    expected, actual = audio(source, start), audio(clip, 0)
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


def verify(output):
    report = {"clips": {}, "framing": {}, "captionSamples": []}
    manifest = json.loads(PROPS.read_text(encoding="utf-8"))
    if manifest["durationMs"] != 1170000 or manifest["burnCaptions"] or not manifest["reserveSubtitleSpace"]:
        raise ValueError("Invalid visual review or subtitle layout")
    subtitle = ROOT / "data/captions/industrierobotik-grundlagen-de.review-vq2.srt"
    audio_source = ROOT / "video/public" / manifest["audio"]
    for name, (start, end) in CLIPS.items():
        file = output / f"{name}.mp4"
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
            if not all(max(panel["maxNdcX"], panel["maxNdcY"]) < .93 and panel["minDepth"] > .12 for panel in panels):
                raise ValueError(f"Projected model bounds outside teaching viewport: {scene['id']}")
            report["framing"][scene["id"]] = panels
    for name, seconds in {**{k: row[0] for k, row in MOTIFS.items()}, **DETAILS}.items():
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
            if not proof.exists():
                run([*base, "-vf", overlay, "-frames:v", "1", "-update", "1", "-n", str(proof)])
            report["captionSamples"].append({"name": name, "sourceS": seconds, "height": height})
    (output / "Referenzpruefung.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stills", "clips", "verify"))
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if args.mode == "clips":
        for name, (start, end) in CLIPS.items():
            file = output / f"{name}.mp4"
            if not file.exists():
                remotion("render", file, [f"--frames={start*30}-{end*30-1}", "--concurrency=5", "--codec=h264", "--audio-codec=aac"])
    elif args.mode == "verify":
        verify(output)
    else:
        for name, (seconds, _, _) in MOTIFS.items():
            still(output, name, seconds)
        for name, seconds in DETAILS.items():
            still(output, name, seconds)
        if not (output / "Vorher-Nachher.jpg").exists():
            comparison_sheet(output)


if __name__ == "__main__":
    main()
