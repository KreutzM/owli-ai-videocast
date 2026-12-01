"""Verify publishing media against the approved robotics film and narration masters."""

import argparse
import json
import subprocess
from array import array
from fractions import Fraction
from pathlib import Path

from owli_pipeline.publishing import FPS, chapters, read_subtitles
from owli_pipeline.render_provenance import provenance_path, sha256, verify_render
from owli_pipeline.validation import load_episode
from publishing_assemble import (
    AUDIO,
    EP,
    MANIFEST,
    RENDERS,
    ROOT,
    SOURCE,
    SOURCE_HASHES,
    STEM,
    expected_cues,
    source_cues,
    verify_sources,
)
from review_reference import clip_audio_match


def probe(path: Path, *options: str) -> dict:
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", *options, "-of", "json", str(path)]))


def packets(path: Path) -> list[dict]:
    return probe(path, "-select_streams", "v:0", "-show_packets", "-show_data_hash", "sha256",
                 "-show_entries", "packet=pts,data_hash")["packets"]


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def frame_hash(path: Path, frame: int) -> str:
    output = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1",
        "-ss", f"{frame / FPS:.6f}", "-i", str(path),
        "-map", "0:v:0", "-frames:v", "1", "-threads:v", "1", "-f", "framemd5", "-",
    ], text=True)
    return output.strip().splitlines()[-1].rsplit(",", 1)[-1].strip()


def peak(path: Path, start: float, length: float) -> int:
    samples = array("h", subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", str(start), "-i", str(path),
        "-t", str(length), "-map", "0:a:0", "-f", "s16le", "-",
    ]))
    return max(map(abs, samples))


def verify(out: Path, package: Path) -> dict:
    verify_sources()
    approved_sources = {}
    for path, digest in SOURCE_HASHES.items():
        sidecar = provenance_path(path)
        record = json.loads(sidecar.read_text(encoding="utf-8"))
        check(record["outputSha256"] == digest, f"Approved source provenance disagrees: {path.name}")
        approved_sources[path.name] = {"sha256": digest, "provenanceSha256": sha256(sidecar),
                                      "gitCommit": record["inputs"]["gitCommit"]}
    episode = load_episode(MANIFEST)
    video = out / f"{STEM}.mp4"
    srt = video.with_suffix(".srt")
    video_info, audio = probe(video, "-show_streams")["streams"]
    check(video_info["codec_name"] == "h264" and audio["codec_name"] == "aac", "Unexpected codecs")
    check((video_info["width"], video_info["height"], Fraction(video_info["avg_frame_rate"])) ==
          (1920, 1080, 30), "Unexpected video format")
    check(Fraction(video_info["duration"]) == Fraction(audio["duration"]) == 1215, "Incorrect duration")

    original, release = packets(SOURCE), packets(video)
    ticks = Fraction(video_info["time_base"])
    check(len(original) == 35100 and len(release) == 36450, "Incorrect frame count")
    check(sorted(packet["pts"] for packet in release) == [i / (ticks * FPS) for i in range(len(release))],
          "Non-uniform video timestamps")
    for before, after in zip(original, release[150:35250], strict=True):
        check(before["data_hash"] == after["data_hash"] and (after["pts"] - before["pts"]) * ticks == 5,
              "Main video payload or timing changed")

    scenes = {}
    for scene in episode["scenes"]:
        at = (scene["startMs"] + scene["endMs"]) * FPS // 2000
        source_hash = frame_hash(SOURCE, at)
        check(source_hash == frame_hash(video, at + 150), f"Decoded frame changed in {scene['id']}")
        scenes[scene["id"]] = {"sourceFrame": at, "releaseFrame": at + 150, "decodedFrameMd5": source_hash}

    captions = read_subtitles(srt, 1215)
    check(captions == expected_cues(episode), "Caption text or offset differs")
    cues = source_cues(episode)
    count_words = sum(len(cue["text"].split()) for cue in cues)
    check((len(cues), count_words, len(captions) - len(cues)) == (257, 2220, 6), "Caption count differs")
    package_captions = read_subtitles(package / "subtitles.srt", 1215)
    check(len(captions) == len(package_captions) and all(
        (a["startMs"], a["endMs"], a["text"].split()) == (b["startMs"], b["endMs"], b["text"].split())
        for a, b in zip(captions, package_captions, strict=True)
    ), "Package caption text or timing differs")
    metadata = json.loads((EP / "publishing.json").read_text(encoding="utf-8"))
    chapter_text = chapters(episode, metadata)
    check(chapter_text == (package / "chapters.txt").read_text(encoding="utf-8").strip(), "Package chapters differ")

    audio_samples = {
        str(second): clip_audio_match(AUDIO, video, second, second + 4, second + 5)
        for second in (0, 49, 155, 284, 440, 520, 667, 744, 815, 943, 1060, 1133, 1160)
    }
    funding = ROOT / episode["branding"]["narration"]
    funding_samples = {str(second): clip_audio_match(funding, video, second, second + 4, second + 1177)
                       for second in (0, 6, 12, 19)}
    silence = {"introPeak": peak(video, 0, 5), "holdPeak": peak(video, 1175, 2)}
    check(max(silence.values()) <= 2, f"Unexpected signal in silent intervals: {silence}")
    for path in (video, srt, out / "SHA256SUMS"):
        record = json.loads(provenance_path(path).read_text(encoding="utf-8"))
        verify_render(path, record["inputs"], record["job"])
        for name, digest in record["inputs"]["files"].items():
            check(sha256(ROOT / name) == digest, f"Provenance input changed: {name}")
    check(sha256(video) == sha256(package / "video.mp4"), "Package video differs")
    subprocess.run(["sha256sum", "--check", "checksums.sha256"], cwd=package, check=True)
    subprocess.run(["sha256sum", "--check", "SHA256SUMS"], cwd=out, check=True)
    return {
        "durationSeconds": 1215, "frameCount": len(release), "unchangedMainPicturePackets": len(original),
        "approvedSources": approved_sources,
        "mainPictureOffsetMs": 5000, "decodedFrameSamples": scenes, "mainAudioSamples": audio_samples,
        "fundingAudioSamples": funding_samples, "silencePeaksS16": silence, "mainCues": len(cues),
        "mainWords": count_words, "fundingCues": len(captions) - len(cues), "chapters": chapter_text.splitlines(),
        "videoSha256": sha256(video), "subtitleSha256": sha256(srt),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=RENDERS / "publishing")
    parser.add_argument("--package", type=Path, default=ROOT / "data/publishing/industrierobotik-de")
    args = parser.parse_args()
    report = verify(args.out.resolve(), args.package.resolve())
    with (args.out / "Pruefprotokoll.json").open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
