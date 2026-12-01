"""Assemble the approved robotics picture stream, existing audio masters and timed captions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owli_pipeline.postbranding import encode_card, ffmpeg, join_branding
from owli_pipeline.publishing import FPS, _timing, read_subtitles
from owli_pipeline.render_provenance import render_artifact, render_inputs, sha256
from owli_pipeline.subtitles import write_srt
from owli_pipeline.validation import ROOT, load_episode

EP = Path(__file__).resolve().parent
RENDERS = ROOT / "data/renders/industrierobotik-grundlagen"
SOURCE = RENDERS / "review-final/Industrierobotik-Final-Review-DE.mp4"
SOURCE_SRT = SOURCE.with_suffix(".srt")
SOURCE_HASHES = {
    SOURCE: "5c0123657e2f427c02bfae568ebd4fa402aaac72d016844ef907f4f63869221e",
    SOURCE_SRT: "99f406052eda780c9d1cfb6d63bc77ce9c12af82af47d8706c64228ac224803a",
}
MANIFEST = EP / "publishing-projektbranding-episode.json"
AUDIO = ROOT / "data/audio/industrierobotik-charon-1/abmischung-2/Industrierobotik-Charon-DE-Review.wav"
FUNDING = ROOT / "episodes/04-projekt-vorstellung-inclulearn-ai/de/publishing.json"
STEM = "Industrierobotik-Publishing-DE"


def verify_sources() -> None:
    for source, expected in SOURCE_HASHES.items():
        if sha256(source) != expected:
            raise ValueError(f"Approved source does not match its SHA-256: {source}")


def shift(cues: list[dict], offset_ms: int) -> list[dict]:
    return [{**cue, "startMs": cue["startMs"] + offset_ms, "endMs": cue["endMs"] + offset_ms} for cue in cues]


def source_cues(episode: dict) -> list[dict]:
    return read_subtitles(SOURCE_SRT, episode["durationMs"] / 1000)


def expected_cues(episode: dict) -> list[dict]:
    intro, _, outro, _ = _timing(episode)
    funding = json.loads(FUNDING.read_text(encoding="utf-8"))["fundingCaptions"]
    return shift(source_cues(episode), round(intro * 1000 / FPS)) + shift(funding, round(outro * 1000 / FPS))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=RENDERS / "publishing")
    parser.add_argument("--cards", type=Path, required=True, help="Directory with the two encoded cards")
    parser.add_argument("--hold", type=Path, help="Reuse an existing encoded hold for byte-exact remuxing")
    args = parser.parse_args()
    verify_sources()
    episode = load_episode(MANIFEST)
    intro, body_end, outro, total = _timing(episode)
    audio_outro = ROOT / episode["branding"]["narration"]
    out = args.out.resolve()
    still, pause = out / "schlussbild.png", out / "pause.mp4"
    video, srt = out / f"{STEM}.mp4", out / f"{STEM}.srt"
    opening, credits = (args.cards.resolve() / name for name in ("vorspann.mp4", "nachspann.mp4"))
    paths = [*SOURCE_HASHES, AUDIO, FUNDING, MANIFEST, EP / "publishing_assemble.py",
             ROOT / "pipeline/owli_pipeline/postbranding.py", opening, credits, audio_outro]
    if args.hold:
        pause = args.hold.resolve()
        paths.append(pause)

    def snapshot() -> dict:
        return render_inputs(ROOT, paths, {"fps": FPS, "boundaries": [intro, body_end, outro, total]})

    inputs = snapshot()
    if not args.hold:
        render_artifact(still, inputs, {"type": "last-frame"}, lambda target: ffmpeg(
            "-threads", "1", "-sseof", "-0.034", "-i", str(SOURCE),
            "-frames:v", "1", "-update", "1", str(target)))
        render_artifact(pause, inputs, {"type": "hold", "frames": outro - body_end},
                        lambda target: encode_card(still, target, outro - body_end))
    segments = [(opening, intro), (SOURCE, body_end - intro), (pause, outro - body_end), (credits, total - outro)]
    render_artifact(video, inputs, {"type": "stream-copy", "pauseSha256": sha256(pause)}, lambda target: join_branding(
        target, segments, AUDIO, intro_ms=round(intro * 1000 / FPS), outro_ms=round(outro * 1000 / FPS),
        narration=audio_outro, total_ms=round(total * 1000 / FPS)), confirm_inputs=snapshot)
    render_artifact(srt, inputs, {"type": "captions"}, lambda target: write_srt(expected_cues(episode), target))
    listing = "".join(f"{sha256(path)}  {path.name}\n" for path in (video, srt))
    render_artifact(out / "SHA256SUMS", inputs, {"type": "checksums"},
                    lambda target: target.write_text(listing, encoding="utf-8"))


if __name__ == "__main__":
    main()
