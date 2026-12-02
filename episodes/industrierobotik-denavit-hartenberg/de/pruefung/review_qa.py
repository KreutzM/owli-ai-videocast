"""Verify the actual 720p DH review and generate film contact sheets."""

import argparse
import itertools
import json
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np


def checked(*command, **kwargs):
    return subprocess.check_output(command, **kwargs)


def decode_audio(path):
    raw = checked("ffmpeg", "-v", "error", "-threads", "2", "-i", str(path),
                  "-map", "0:a:0", "-ac", "1", "-ar", "8000", "-f", "f32le", "-")
    return np.frombuffer(raw, dtype=np.float32)


def alignment(movie, master, timeline):
    expected, decoded = decode_audio(master), decode_audio(movie)
    if len(expected)!=1140*8000 or abs(len(decoded)-len(expected)) > 1024:
        raise ValueError(f"Audio length mismatch: {len(expected)} and {len(decoded)}")
    if float(np.max(np.abs(expected))) >= .999:
        raise ValueError("Clipping found in Charon master")
    seen = set()
    windows = []
    radius, span = 400, 8000
    for item in timeline:
        if item["scene"] in seen:
            continue
        seen.add(item["scene"])
        start = item["startSample"]//3 + 4800
        source = expected[start:start+span].astype(np.float64)
        candidate = decoded[start-radius:start+span+radius].astype(np.float64)
        dots = np.correlate(candidate, source, mode="valid")
        rms = np.sqrt(np.convolve(candidate**2, np.ones(span), mode="valid")
                      * np.dot(source, source))
        similarity = dots / np.maximum(rms, 1e-10)
        lag = int(np.argmax(similarity))
        score = float(similarity[lag])
        if score < .985 or abs(lag-radius) > 8:
            raise ValueError(f"Audio mismatch in {item['scene']}: {score}, {lag-radius} samples")
        windows.append({"scene": item["scene"], "time": start/8000, "offsetSamples8k": lag-radius,
                        "normalizedCorrelation": score})
    return windows


def sheet(movie, frame_numbers, width, cols, target):
    choose = "+".join(f"eq(n,{n})" for n in frame_numbers)
    rows = (len(frame_numbers)+cols-1)//cols
    h = width*9//16
    filters = (f"select='{choose}',scale={width}:{h},pad={width}:{h+22}:0:22:color=0x102331,"
               "drawtext=text='%{pts\\:hms}':x=8:y=2:fontsize=16:fontcolor=white,"
               f"tile={cols}x{rows}:padding=4:margin=4:color=0x07121b")
    subprocess.run(["ffmpeg","-v","error","-n","-threads","2","-i",str(movie),"-filter_threads","1",
                    "-vf",filters,"-frames:v","1","-q:v","2","-update","1",str(target)],check=True)


def isolated_frame_detail(movie, count):
    """Find one-frame interruptions while discounting persistent scene cuts."""
    raw = checked("ffmpeg", "-v", "error", "-threads", "2", "-i", str(movie),
                  "-filter_threads", "1", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-")
    frames = np.frombuffer(raw, dtype=np.uint8).reshape((count, 160 * 90))
    highest = (-float("inf"), 0)
    for start in range(1, count - 1, 200):
        stop = min(start + 200, count - 1)
        previous = frames[start - 1:stop - 1].astype(np.int16)
        current = frames[start:stop].astype(np.int16)
        following = frames[start + 1:stop + 1].astype(np.int16)
        abrupt = np.minimum(np.abs(current - previous), np.abs(current - following)).mean(axis=1)
        score = abrupt - 0.4 * np.abs(following - previous).mean(axis=1)
        index = int(np.argmax(score))
        highest = max(highest, (float(score[index]), start + index))
    score, frame = highest
    if score > 4:
        raise ValueError(f"Isolated picture interruption at frame {frame}: {score:.3f}")
    return {"frame": frame, "score": score}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("master", type=Path)
    parser.add_argument("captions", type=Path)
    args = parser.parse_args()
    work = args.movie.parent
    info = json.loads(checked("ffprobe","-v","error","-show_streams","-show_format",
                              "-of","json",str(args.movie)))
    streams = info["streams"]
    if Counter((s["codec_type"],s["codec_name"]) for s in streams)!=Counter(
            [("video","h264"),("audio","aac")]):
        raise ValueError("Unexpected stream layout")
    v = next(s for s in streams if s["codec_type"]=="video")
    assert (v["width"],v["height"],v["avg_frame_rate"],v["nb_frames"])==(1280,720,"15/1","17100")
    assert float(v["duration"])==1140 and all(abs(float(s["start_time"]))<=.001 for s in streams)
    subprocess.run(["ffmpeg","-v","error","-xerror","-threads","2","-i",str(args.movie),"-f","null","-"],check=True)
    (work/"ffprobe.json").write_text(json.dumps(info,indent=2)+"\n")
    strips = checked("ffmpeg", "-v","error","-threads","2","-i",str(args.movie),
                     "-filter_threads","1","-vf","crop=1280:114:0:606,scale=120:10,format=rgb24","-f","rawvideo","-")
    if len(strips) != 17100*120*10*3:
        raise ValueError("Wrong number of subtitle-area samples")
    band_peak = max(strips)
    if band_peak > 68:
        areas = np.frombuffer(strips, dtype=np.uint8).reshape((17100, 120*10*3))
        frame = int(np.argmax(areas.max(axis=1)))
        raise ValueError(f"Unexpected detail in the subtitle area at frame {frame}: RGB {band_peak}")
    picture_spike = isolated_frame_detail(args.movie, 17100)
    manifest = json.loads(args.manifest.read_text())
    timeline = json.loads((args.master.parent/"timeline.json").read_text())
    windows = alignment(args.movie,args.master,timeline)
    cues = json.loads(args.captions.read_text())
    assert all(0<=c["startMs"]<c["endMs"]<=1140000 for c in cues)
    assert all(a["endMs"]<=b["startMs"] for a,b in itertools.pairwise(cues))
    assert all(len(c["text"].splitlines())<=2 for c in cues)
    assert max(len(l) for c in cues for l in c["text"].splitlines())<=42
    words = json.loads((args.master.parent/"corrected.words.json").read_text())
    assert " ".join(w["text"] for w in words)==" ".join(" ".join(c["text"].split()) for c in cues)
    scenes = manifest["scenes"]
    centers = [((s["startMs"]+s["endMs"])*15)//2000 for s in scenes]
    sheet(args.movie,centers,384,4,work/"Kontaktbogen-18-Szenen.jpg")
    grid = list(range(0,17100,180))
    for k,i in enumerate(range(0,len(grid),24),1):
        sheet(args.movie,grid[i:i+24],320,6,work/f"Raster-{k}.jpg")
    cuts = [(s["startMs"]*15)//1000 for s in scenes[1:]]
    around = [f for n in cuts for f in (n-1,n)]
    sheet(args.movie,around,320,6,work/"Kontaktbogen-17-Schnitte.jpg")
    result = {"frameCount":17100,"durationSeconds":1140,"fullDecode":True,"darkBandMaxRgb":band_peak,
              "highestIsolatedFrameScore":picture_spike,
              "subtitleCues":len(cues),"exactCaptionWords":len(words),"syncWindows":windows,
              "rasterSeconds":12,"rasterFrames":len(grid),"cutFrames":len(around)}
    (work/"Pruefprotokoll.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False))


if __name__=="__main__":
    main()
