"""Render and audit the isolated Full-HD Charon review with Remotion and FFmpeg."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

from owli_pipeline.render_provenance import sha256
from render_review import ROOT, ReviewRenderer
from review_reference import FINAL_CLIPS, clip_arguments, clip_audio_match, run

OUTPUT = ROOT / "data/renders/industrierobotik-grundlagen/review-final"
NAME = "Industrierobotik-Final-Review-DE"
FPS, FRAMES = 30, 35100
PART_FRAMES = 3600
RANGE = list(range(0, FRAMES, PART_FRAMES))


def probe(path: Path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))


def picture(info, count):
    stream = info["streams"][0]
    values = (stream["codec_name"], stream["width"], stream["height"], stream["avg_frame_rate"],
              int(stream["nb_frames"]), int(stream.get("closed_captions", 0)))
    if values != ("h264", 1920, 1080, "30/1", count, 0):
        raise ValueError(f"Unexpected picture stream: {values}")


def render_full(renderer, output, concurrency):
    inputs = renderer.snapshot()
    for name, (start, end) in FINAL_CLIPS.items():
        renderer.verify(output / f"referenzen/{name}.mp4",
                        {"kind": "render", "arguments": clip_arguments(start, end)}, inputs)
    report = output / "referenzen/Referenzpruefung.json"
    reference = json.loads(report.read_text(encoding="utf-8"))
    renderer.verify(report, {"report": reference}, inputs)
    if set(reference["clips"]) != set(FINAL_CLIPS) or not reference["captionSamples"]:
        raise ValueError("Check all final reference clips and the subtitle zone first")
    parts = output / "teile"
    parts.mkdir(parents=True, exist_ok=True)
    files = []
    for index, first in enumerate(RANGE, start=1):
        end = min(first + PART_FRAMES, FRAMES)
        target = parts / f"teil-{index:02}.mp4"
        arguments = [f"--frames={first}-{end-1}", f"--concurrency={concurrency}", "--codec=h264",
                     "--x264-preset=fast", "--image-format=jpeg", "--jpeg-quality=95", "--muted"]
        print(f"Abschnitt {index:02}/{len(RANGE)} · Frames {first}–{end-1}", flush=True)
        stats = parts / f"teil-{index:02}-ressourcen.txt"
        log = parts / f"teil-{index:02}.log"
        renderer.render(target, "render", arguments, timing=stats, log=log)
        meta = probe(target)
        picture(meta, end - first)
        if len(meta["streams"]) != 1:
            raise ValueError(f"Expected a silent render part: {target}")
        files.append(target)
    concat_data = "".join(f"file '{path.name}'\n" for path in files)
    concat = parts / "concat.txt"
    renderer.prepare(concat, {"parts": [sha256(path) for path in files]},
                     lambda target: target.write_text(concat_data, encoding="utf-8"))
    mux = ["-safe", "0", "-f", "concat", "-i", str(concat), "-i", str(renderer.audio),
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart"]
    renderer.prepare(output / f"{NAME}.mp4",
                     {"mux": mux, "parts": [sha256(path) for path in files]},
                     lambda target: run(["ffmpeg", "-v", "error", "-n", *mux, str(target)]))
    renderer.prepare(output / f"{NAME}.srt", {"source": sha256(renderer.subtitle)},
                     lambda target: shutil.copyfile(renderer.subtitle, target))


def contact_sheet(video, target, frames, columns=5, width=320):
    height = width * 9 // 16
    rows = (len(frames) + columns-1) // columns
    choice = "+".join(f"eq(n,{frame})" for frame in frames)
    filters = (f"select='{choice}',scale={width}:{height},"
               "drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.72,"
               f"tile={columns}x{rows}:padding=4:margin=4:color=0x07121b")
    run(["ffmpeg", "-v", "error", "-n", "-threads", "4", "-i", str(video), "-filter_threads", "1", "-vf", filters,
         "-frames:v", "1", "-q:v", "2", "-update", "1", str(target)])


def decode_still(video, seconds, width, height, subtitle=None, output=None):
    command = ["ffmpeg", "-v", "error", "-ss", f"{seconds:.5f}", "-threads", "2", "-i", str(video)]
    filters = f"scale={width}:{height},format=yuv420p,setpts=PTS+{seconds}/TB"
    if subtitle:
        filters += f",subtitles={subtitle}"
    command += ["-vf", filters, "-frames:v", "1"]
    if output:
        run([*command, "-n", "-update", "1", str(output)])
        return None
    return subprocess.check_output([*command, "-pix_fmt", "gray", "-f", "rawvideo", "-"])


def resources(output):
    times, rss = [], []
    for path in sorted((output / "teile").glob("*-ressourcen.txt")):
        report = path.read_text(encoding="utf-8")
        entry = re.search(r"\(h:mm:ss or m:ss\): ([\d:.]+)", report)
        memory = re.search(r"Maximum resident set size \(kbytes\): (\d+)", report)
        if not (entry and memory):
            raise ValueError(f"Missing resource data: {path}")
        times.append(sum(float(value)*60**i for i, value in enumerate(reversed(entry[1].split(":")))))
        rss.append(int(memory[1]))
    if len(times) != len(RANGE):
        raise ValueError("Missing resource data for a render part")
    return {"sumRenderWallSeconds": round(sum(times), 2), "maxRssKiB": max(rss), "partsSeconds": times}


def verify_full(renderer, output):
    video = output / f"{NAME}.mp4"
    subtitle = output / f"{NAME}.srt"
    inputs = renderer.snapshot()
    parts = [output / f"teile/teil-{i:02}.mp4" for i in range(1, len(RANGE)+1)]
    mux = ["-safe", "0", "-f", "concat", "-i", str(output / "teile/concat.txt"), "-i", str(renderer.audio),
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart"]
    renderer.verify(video, {"mux": mux, "parts": [sha256(path) for path in parts]}, inputs)
    renderer.verify(subtitle, {"source": sha256(renderer.subtitle)}, inputs)
    metadata = probe(video)
    picture(metadata, FRAMES)
    image, audio = metadata["streams"]
    if (audio["codec_name"], audio["channels"], int(audio["sample_rate"])) != ("aac", 1, 24000):
        raise ValueError("Unexpected AAC track")
    if float(metadata["format"]["duration"]) != 1170 or any(float(s["start_time"]) != 0
                                                              or float(s["duration"]) != 1170 for s in (image, audio)):
        raise ValueError("Unexpected picture or audio duration")
    print("Vollständige Dekodierung", flush=True)
    run(["ffmpeg", "-v", "error", "-xerror", "-threads", "4", "-i", str(video), "-map", "0:v", "-map", "0:a", "-f", "null", "-"])
    scenes = renderer.manifest["scenes"]
    if len(scenes) != 20 or renderer.manifest["burnCaptions"] or not renderer.manifest["reserveSubtitleSpace"]:
        raise ValueError("Unexpected review scene or subtitle configuration")
    print("Synchronitäts- und Untertitelprüfung", flush=True)
    sync, captions = {}, []
    for scene in scenes:
        start, end = scene["startMs"]/1000, scene["endMs"]/1000
        # The 4 seconds after the first spoken cue avoid the introductory silence of the scene.
        cue = next(c for c in renderer.manifest["captions"] if start*1000 <= c["startMs"] < end*1000)
        at = cue["startMs"]/1000
        sync[scene["id"]] = clip_audio_match(renderer.audio, video, at, min(at+4, end), clip_start=at)
        double = next((c for c in renderer.manifest["captions"]
                       if start*1000 <= c["startMs"] < end*1000 and "\n" in c["text"]), None)
        if not double:
            continue
        tick = (double["startMs"]+double["endMs"])/2000
        for width, height in ((1920, 1080), (1280, 720)):
            dry = decode_still(video, tick, width, height)
            wet = decode_still(video, tick, width, height, subtitle)
            boundary = width * int(height * .84)
            if dry[:boundary] != wet[:boundary] or dry[boundary:] == wet[boundary:]:
                raise ValueError(f"Caption overlaps lesson content at {tick}: {height}p")
            captions.append({"scene": scene["id"], "seconds": tick, "height": height})
    print("Kontaktbögen und Übergänge aus der fertigen MP4", flush=True)
    digest = sha256(video)

    def sheet(name, frames, columns=5, width=320):
        renderer.prepare(output / name, {"videoSha256": digest, "frames": frames, "columns": columns, "width": width},
                         lambda target: contact_sheet(video, target, frames, columns, width))

    midpoints = [(scene["startMs"]+scene["endMs"])*FPS//2000 for scene in scenes]
    sheet("Kontaktbogen-20-Szenen.jpg", midpoints)
    regular = list(range(0, FRAMES, 12*FPS))
    for i, first in enumerate(range(0, len(regular), 25), start=1):
        sheet(f"Stichproben-12s-{i}.jpg", regular[first:first+25])
    cut_frames = [(scene["startMs"]*FPS + 999)//1000 for scene in scenes[1:]]
    pairs = [frame for cut in cut_frames for frame in (cut-1, cut)]
    for i, first in enumerate(range(0, len(pairs), 20), start=1):
        sheet(f"Szenenuebergaenge-{i}.jpg", pairs[first:first+20], columns=4)
    details = [235, 285, 440, 466, 479, 512, 520, 576, 584, 742, 744, 762, 805, 813.5,
               818.5, 823, 830, 859, 889, 1099, 1105.8, 1121, 1136]
    sheet("Fachdetails.jpg", [round(second*FPS) for second in details], columns=4, width=480)
    for name, seconds in {"TCP":285, "2R":466, "DH":818.5, "Vergleich":1105.8}.items():
        renderer.prepare(output / f"SRT-{name}-1080p.png", {"videoSha256": digest, "seconds": seconds, "srt": sha256(subtitle)},
                         lambda target, t=seconds: decode_still(video, t, 1920, 1080, subtitle, target))
    technical = {"videoSha256":digest, "srtSha256":sha256(subtitle),
                 "ffprobe":metadata, "completeDecode":True, "sync":sync, "captions":captions,
                 "sceneCount":len(scenes), "cutFrames":cut_frames, "regularSampleFrames":regular,
                 "technicalSampleFrames":[round(second*FPS) for second in details], "resources":resources(output)}
    for dest, content in {"ffprobe.json": metadata, "Pruefprotokoll.json": technical}.items():
        renderer.prepare(output / dest, {"videoSha256": digest, "proof": dest, "srt": sha256(subtitle)},
                         lambda target, payload=content: target.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n",
                                                                          encoding="utf-8"))
    hashes = f"{digest}  {video.name}\n{sha256(subtitle)}  {subtitle.name}\n"
    renderer.prepare(output / "SHA256SUMS", {"hashes": hashes}, lambda target: target.write_text(hashes, encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("render", "verify"))
    parser.add_argument("--out", type=Path, default=OUTPUT)
    parser.add_argument("--concurrency", type=int, default=6)
    args = parser.parse_args()
    renderer = ReviewRenderer("review-final")
    if args.mode == "render":
        render_full(renderer, args.out.resolve(), args.concurrency)
    else:
        verify_full(renderer, args.out.resolve())


if __name__ == "__main__":
    main()
