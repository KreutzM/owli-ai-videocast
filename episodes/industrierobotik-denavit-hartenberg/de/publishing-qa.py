"""Verify the DH publishing cut, then extract the local branding review clip."""

import argparse
import json
import runpy
import shutil
import subprocess
import sys
from array import array
from fractions import Fraction
from pathlib import Path

from owli_pipeline.postbranding import ffmpeg
from owli_pipeline.publishing import FPS, _timing, chapters, load_publication, read_subtitles
from owli_pipeline.render_provenance import provenance_path, render_artifact, render_inputs, sha256
from owli_pipeline.subtitles import write_srt
from owli_pipeline.validation import ROOT

EP = Path(__file__).resolve().parent
SOURCES = runpy.run_path(str(EP / "publishing-master.py"))
MASTER = SOURCES["MASTER"]
AUDIO = SOURCES["AUDIO"]
REFERENCE = EP.parents[1] / "industrierobotik-grundlagen/de"


def probe(path: Path, *options: str) -> dict:
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", *options, "-of", "json", str(path)]))


def packets(path: Path) -> list:
    return probe(path, "-select_streams", "v:0", "-show_packets", "-show_data_hash", "sha256",
                 "-show_entries", "packet=pts,dts,duration,flags,data_hash")["packets"]


def picture_payloads(path: Path) -> list[str]:
    # The concat demuxer can repeat SPS/PPS at keyframes. Compare the packet
    # bytes after removing just those two parameter set types from both sides.
    rows = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c:v", "copy",
        "-bsf:v", "filter_units=remove_types=7|8", "-f", "framehash", "-",
    ], text=True).splitlines()
    return [line.rsplit(",", 1)[-1].strip() for line in rows if not line.startswith("#")]


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def frame_hash(path: Path, frame: int) -> str:
    result = subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{max(0, (frame - .001) / FPS):.6f}",
        "-i", str(path), "-map", "0:v:0", "-frames:v", "1", "-threads:v", "1", "-f", "framemd5", "-",
    ], text=True)
    return result.splitlines()[-1].rsplit(",", 1)[-1].strip()


def peak(video: Path, start: float, length: float) -> int:
    samples = array("h", subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "1", "-ss", str(start), "-i", str(video), "-t", str(length),
        "-map", "0:a:0", "-f", "s16le", "-",
    ]))
    return max(map(abs, samples))


def check_master(out: Path, package: Path, metadata_path: Path) -> dict:
    live = out / "Denavit-Hartenberg-Publishing-DE.mp4"
    source_srt = MASTER.with_suffix(".srt")
    release_srt = live.with_suffix(".srt")
    for path, digest in SOURCES["EXPECTED"].items():
        check(sha256(path) == digest, f"Approved source changed: {path.name}")
    metadata, ep, _ = load_publication(metadata_path)
    intro, body, outro, total = _timing(ep)
    duration = Fraction(total, FPS)
    offset = Fraction(intro, FPS)
    outro_time = Fraction(outro, FPS)
    narration = ep["branding"].get("narration")
    info = probe(live, "-show_streams", "-show_format")
    video, audio = info["streams"]
    check((video["codec_name"], audio["codec_name"]) == ("h264", "aac"), "Unexpected tracks")
    check((video["width"], video["height"], Fraction(video["avg_frame_rate"])) == (1920, 1080, FPS),
          "Unexpected video dimensions or rate")
    check(Fraction(video["duration"]) == Fraction(audio["duration"]) == duration, "Unexpected duration")
    original, release = packets(MASTER), packets(live)
    ticks = Fraction(video["time_base"])
    check(len(original) == 34200 and len(release) == total, "Unexpected frame count")
    check(sorted(p["pts"] for p in release) == [n / (ticks * FPS) for n in range(total)], "Video PTS are not uniform")
    check(picture_payloads(MASTER) == picture_payloads(live)[intro:body], "Encoded main picture data differs")
    changed_headers = 0
    for before, after in zip(original, release[intro:body], strict=True):
        check((after["pts"] - before["pts"]) * ticks == offset, "Main picture time offset differs")
        changed_headers += before["data_hash"] != after["data_hash"]
    frame_checks = {}
    for scene in ep["scenes"]:
        at = (scene["startMs"] + scene["endMs"]) * FPS // 2000
        digest = frame_hash(MASTER, at)
        check(digest == frame_hash(live, at + intro), f"Decoded scene frame differs: {scene['id']}")
        frame_checks[scene["id"]] = digest
    cues = read_subtitles(source_srt, ep["durationMs"] / 1000)
    funding_cues = SOURCES["funding_cues"]() if narration else []
    expected = [(cue["startMs"] + int(when * 1000), cue["endMs"] + int(when * 1000), cue["text"].split())
                for captions, when in ((cues, offset), (funding_cues, outro_time)) for cue in captions]
    for path in (release_srt, package / "subtitles.srt"):
        actual = [(cue["startMs"], cue["endMs"], cue["text"].split()) for cue in read_subtitles(path, float(duration))]
        check(actual == expected, f"Cue text or offset differs: {path}")
    check((package / "chapters.txt").read_text().strip() == chapters(ep, metadata), "Chapter file differs")
    for path in (live, release_srt, out / "thumbnail.jpg"):
        record = json.loads(provenance_path(path).read_text())
        check(record["outputSha256"] == sha256(path), f"Output provenance differs: {path.name}")
        for name, digest in record["inputs"]["files"].items():
            check(sha256(ROOT / name) == digest, f"Provenance input changed: {name}")
    check(sha256(live) == sha256(package / "video.mp4"), "Publishing package video differs")
    subprocess.run(["sha256sum", "--quiet", "-c", "checksums.sha256"], cwd=package, check=True)
    sys.path.insert(0, str(REFERENCE))
    match_audio = runpy.run_path(str(REFERENCE / "review_reference.py"))["clip_audio_match"]
    audio_examples = {second: match_audio(AUDIO, live, second, second + 4, second + float(offset))
                      for second in (0, 48, 138, 269, 402, 532, 705, 793, 848, 999, 1128)}
    peaks = {"intro": peak(live, 0, float(offset)), "pause": peak(live, body/FPS, (outro-body)/FPS)}
    funding_examples = {}
    if narration:
        funding_examples = {second: match_audio(ROOT / narration, live, second, second + 4, second + float(outro_time))
                            for second in (0, 6, 12, 19)}
        peaks["outroTail"] = peak(live, float(duration) - 5, 5)
    else:
        peaks["outro"] = peak(live, float(outro_time), (total-outro)/FPS)
    check(max(peaks.values()) <= 2, f"Unexpected signal in silent parts: {peaks}")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", str(live),
                    "-f", "null", "-"], check=True)
    (out / "ffprobe.json").write_text(json.dumps(info, indent=2) + "\n")
    return {"fullDecode": True, "durationSeconds": int(duration), "frames": total, "mainPackets": len(original),
            "mainOffsetMs": int(offset*1000), "packetsWithRepeatedHeaders": changed_headers, "sceneFrameMd5": frame_checks, "audioMatches": audio_examples,
            "fundingAudioMatches": funding_examples, "silencePeak16Bit": peaks,
            "mainEndSeconds": body // FPS, "outroStartSeconds": int(outro_time),
            "subtitleCount": len(expected), "mainSubtitleCount": len(cues), "fundingSubtitleCount": len(funding_cues),
            "subtitleWords": sum(len(x[2]) for x in expected)}


def proof_clip(out: Path, duration: int, end_start: int) -> None:
    src = out / "Denavit-Hartenberg-Publishing-DE.mp4"
    dest = out / "Denavit-Hartenberg-Branding-Pruefclip.mp4"
    clip_duration = 12 + duration - end_start
    inputs = render_inputs(ROOT, [src, src.with_suffix(".srt"), Path(__file__).resolve()],
                           {"intervalsSeconds": [[0, 12], [end_start, duration]]})
    render_artifact(dest, inputs, {"kind": "branding-preview"}, lambda target: ffmpeg(
        "-threads", "2", "-t", "12", "-i", str(src), "-threads", "2", "-ss", str(end_start), "-i", str(src),
        "-filter_complex_threads", "1", "-filter_complex",
        f"[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][joined];[joined]atrim=duration={clip_duration}[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-threads:v", "3", "-crf", "18",
        "-c:a", "aac", "-movflags", "+faststart", str(target)))
    clip_video, clip_audio = probe(dest, "-show_streams")["streams"]
    check(int(clip_video["nb_frames"]) == clip_duration*FPS
          and Fraction(clip_video["duration"]) == Fraction(clip_audio["duration"]) == clip_duration,
          "Unexpected proof clip duration")
    cues = read_subtitles(src.with_suffix(".srt"), duration)
    cuts = [(0, 12000, 0), (end_start*1000, duration*1000, 12000)]
    excerpts = [{**cue, "startMs": max(cue["startMs"], start)-start+dest_start,
                 "endMs": min(cue["endMs"], end)-start+dest_start}
                for start, end, dest_start in cuts for cue in cues if cue["startMs"] < end and start < cue["endMs"]]
    render_artifact(dest.with_suffix(".srt"), inputs, {"kind": "preview-captions"},
                    lambda target: write_srt(excerpts, target))


def final_level(path: Path, start: int, length: int) -> dict:
    run = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-threads", "1", "-ss", str(start), "-i", str(path),
        "-map", "0:a:0", "-af", f"atrim=duration={length},loudnorm=print_format=json",
        "-f", "null", "-",
    ], check=True, text=True, capture_output=True)
    stats = json.loads(run.stderr[run.stderr.rfind("{"):])
    return {"lufs": float(stats["input_i"]), "truePeakDbtp": float(stats["input_tp"])}


def teaching_audio(path: Path, stop: int) -> tuple[list[dict], str]:
    stream, = probe(path, "-select_streams", "a:0", "-show_entries", "stream=time_base")["streams"]
    packets = probe(path, "-select_streams", "a:0", "-show_packets", "-show_data_hash", "sha256",
                    "-show_entries", "packet=pts,duration,data_hash")["packets"]
    boundary = stop / Fraction(stream["time_base"])
    before_stop = [packet for packet in packets if packet["pts"] < boundary]
    digest = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-t", str(stop), "-map", "0:a:0",
        "-c:a", "pcm_s16le", "-f", "hash", "-hash", "sha256", "-",
    ], text=True).strip()
    return before_stop, digest


def verify_finish(out: Path, package: Path, metadata_path: Path, result: dict) -> dict:
    finish = runpy.run_path(str(EP / "publishing-finish.py"))
    baseline, stem, proof = (finish[key] for key in ("BASELINE", "STEM", "PROOF"))
    prior, current = baseline / f"{stem}.mp4", out / f"{stem}.mp4"
    source_proof, current_proof = baseline / f"{proof}.mp4", out / f"{proof}.mp4"
    check(packets(prior) == packets(current), "PUB-01: publishing picture packets or timecodes changed")
    check(len(packets(current_proof)) == 1770 and packets(source_proof) == packets(current_proof),
          "PUB-01: the branding preview picture changed")
    info = probe(current_proof, "-show_streams")
    check(len(info["streams"]) == 2 and all(Fraction(stream["duration"]) == 59 for stream in info["streams"]),
          "Incorrect branding preview duration")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", str(current_proof),
                    "-f", "null", "-"], check=True)
    body, outro, total = (result[k] for k in ("mainEndSeconds", "outroStartSeconds", "durationSeconds"))
    previous_audio, previous_digest = teaching_audio(prior, body)
    final_audio, final_digest = teaching_audio(current, body)
    check(previous_audio == final_audio and previous_digest == final_digest, "PUB-01: teaching narration changed")

    speech_prior, speech_current = (final_level(movie, body - 20, 20) for movie in (prior, current))
    before, after = (final_level(movie, outro, 26) for movie in (prior, current))
    overall = final_level(current, 0, total)
    delta = round(after["lufs"] - before["lufs"], 2)
    check(speech_prior == speech_current and abs(delta - finish["OUTRO_GAIN_DB"]) <= .15,
          f"PUB-01: unexpected level change: {delta} LU")
    check(overall["truePeakDbtp"] < 0 and after["truePeakDbtp"] < 0, "PUB-01: a true peak reaches full scale")
    match_audio = runpy.run_path(str(REFERENCE / "review_reference.py"))["clip_audio_match"]
    narration = ROOT / load_publication(metadata_path)[1]["branding"]["narration"]
    preview_delays = {
        "mainStart": match_audio(AUDIO, current_proof, 0, 4, 5),
        "mainEnd": match_audio(AUDIO, current_proof, 1133, 1137, 12),
        "fundingStart": match_audio(narration, current_proof, 0, 4, 21),
    }
    delays = [*result["audioMatches"].values(), *result["fundingAudioMatches"].values(), *preview_delays.values()]
    check(all(value["lagMs"] == 0 for value in delays), "A measured audio window is out of sync")

    original_cues, cues = (read_subtitles(movie.with_suffix(".srt"), total) for movie in (prior, current))
    check(original_cues[:201] == cues[:201] and len(cues) == 207, "PUB-02: teaching subtitles changed")
    def position(cue):
        return cue["startMs"], cue["endMs"], cue["text"].split()

    check(list(map(position, original_cues)) == list(map(position, cues)), "PUB-02: timing or wording changed")
    line_lengths = [list(map(len, cue["text"].splitlines())) for cue in cues[201:]]
    check(all(1 <= len(lines) <= 2 and max(lines) <= 42 for lines in line_lengths), "PUB-02: line limits exceeded")
    check(sha256(package / "subtitles.srt") == sha256(current.with_suffix(".srt")),
          "PUB-02: the builder changed the reviewed line breaks")
    return {
        "streamCopiedVideoFrames": result["frames"], "streamCopiedProofFrames": 1770,
        "unchangedTeachingAacPackets": len(final_audio), "unchangedTeachingPcmHash": final_digest,
        "mainNarrationEnd": speech_current, "fundingBefore": before, "fundingAfter": after,
        "fundingLoudnessDeltaLu": delta, "overall": overall, "proofAudioMatches": preview_delays,
        "fundingSubtitleLineLengths": line_lengths,
    }


def package_final_documents(out: Path, package: Path, result: dict) -> None:
    finish = result["finalAdjustments"]
    before, after = (finish[key] for key in ("fundingBefore", "fundingAfter"))
    report = out / "Freigabeprotokoll.md"
    report.write_text(
        "# Freigabeprotokoll · Industrierobotik II\n\n"
        "Die unabhängige Prüfung der vorherigen Publishing-Fassung empfahl die Freigabe mit 9/10. "
        "Die beiden dabei genannten Korrekturen sind technisch geprüft.\n\n"
        f"- **PUB-01** · Förderansage um 3 dB abgesenkt. Gemessene Lautheit {before['lufs']:.2f} → "
        f"{after['lufs']:.2f} LUFS. True Peak des gesamten Videos {finish['overall']['truePeakDbtp']:.2f} dBTP. "
        "Die Lehrnarration ist paket- und samplegleich.\n"
        "- **PUB-02** · Sechs Förder-Cues mit maximal zwei Zeilen à 42 Zeichen. "
        "Wortlaut und Zeitmarken aller 207 Cues sind erhalten.\n"
        f"- **Medien** · {result['frames']} unveränderte Videopakete und vollständige Dekodierung. "
        "Hauptfilm, Förderansage und Prüfclip sind in den gemessenen Tonfenstern synchron.\n\n"
        "**Empfehlung:** Diese Publishing-Fassung zur redaktionellen Schlussfreigabe vorlegen.\n", encoding="utf-8")
    for package_name, source in (
        ("video.mp4.provenance.json", provenance_path(out / "Denavit-Hartenberg-Publishing-DE.mp4")),
        ("subtitles.srt.provenance.json", provenance_path(out / "Denavit-Hartenberg-Publishing-DE.srt")),
        ("thumbnail.jpg.provenance.json", provenance_path(out / "thumbnail.jpg")),
        (report.name, report), ("Pruefprotokoll.json", out / "Pruefprotokoll.json"),
    ):
        shutil.copyfile(source, package / package_name)
    checksums = package / "checksums.sha256"
    files = sorted(path for path in package.iterdir() if path.is_file() and path != checksums)
    checksums.write_text("".join(f"{sha256(path)}  {path.name}\n" for path in files))
    subprocess.run(["sha256sum", "--quiet", "-c", checksums.name], cwd=package, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, default=EP / "publishing.json")
    parser.add_argument("--final-adjustments", action="store_true", help="Verify existing stream-copied media")
    args = parser.parse_args()
    out = args.out.resolve()
    result = check_master(out, args.package, args.metadata)
    if args.final_adjustments:
        result["finalAdjustments"] = verify_finish(out, args.package, args.metadata, result)
    else:
        proof_clip(out, result["durationSeconds"], result["mainEndSeconds"] - 7)
    (out / "Pruefprotokoll.json").write_text(json.dumps(result, indent=2) + "\n")
    if args.final_adjustments:
        package_final_documents(out, args.package, result)
    files = sorted(p for p in out.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (out / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in files))
    subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=out, check=True)


if __name__ == "__main__":
    main()
