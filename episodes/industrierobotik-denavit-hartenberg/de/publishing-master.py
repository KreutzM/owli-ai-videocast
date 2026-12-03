"""Frame the approved DH master and prepare its matching publishing files locally."""

import argparse
import base64
import html
import json
import os
import runpy
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from owli_pipeline.cli import prepare
from owli_pipeline.postbranding import encode_card, ffmpeg, join_branding
from owli_pipeline.publishing import FPS, _timing, read_subtitles
from owli_pipeline.render_provenance import render_artifact, render_inputs, sha256
from owli_pipeline.subtitles import write_srt
from owli_pipeline.validation import ROOT, load_episode

EP = Path(__file__).resolve().parent
RENDERS = ROOT / "data/renders/industrierobotik-denavit-hartenberg"
MASTER = RENDERS / "master/Denavit-Hartenberg-Master-DE.mp4"
AUDIO = ROOT / "data/audio/industrierobotik-dh/charon-mix-4/Denavit-Hartenberg-Charon-DE.wav"
MANIFEST = EP / "publishing-projektbranding-episode.json"
CARD_REFERENCE = ROOT / "episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/tafeln.py"
LOGO_ARCHIVE = ROOT / "assets/branding/IncluLearn_ai_LogoSet_Light_Dark_V7_komplett.zip"
THM_LOGO = ROOT / "assets/branding/thm-logo.png"
EU_FLAG = ROOT / "assets/branding/Efre/eu-cofunded-de-horizontal-negative.png"
FUNDING = ROOT / "episodes/04-projekt-vorstellung-inclulearn-ai/de/publishing.json"
FRAME = 675
CROP = "504:570:258:184"
THUMBNAIL = {
    "projectName": "Denavit-Hartenberg", "projectNameFontSize": 54,
    "lines": ["Die Mathematik der", "Roboterkinematik"],
    "series": "Owli-AI Videocasts", "languageLabel": "DE", "artworkLabel": "ABB IRB 2400",
    "artworkAlt": "Oranges ABB-Industrierobotermodell mit sichtbarer Roboterbasis und TCP-Achsen.",
    "contain": False, "accent": "#007569",
}
EXPECTED = {
    MASTER: "e56263ffd8b2d1cf558fc816f48c280e774cbff2fbe6334d345f7bb92d1ce2d3",
    MASTER.with_suffix(".srt"): "c71eb9a7810224a86713252faeb4574481f262954926b3c25590770568332fe9",
    AUDIO: "f2ed34ef6c5d6319f7753ce45ace6585387a5efaa8c89154756c68013984c99c",
}


def still(composition: str, props: Path, target: Path, browser: str, *flags: str) -> None:
    subprocess.run(
        ["node_modules/.bin/remotion", "still", "src/index.ts", composition, str(target),
         f"--props={props}", f"--browser-executable={browser}", "--log=error", *flags],
        check=True, cwd=ROOT / "video",
    )


def funding_cues() -> list[dict]:
    return json.loads(FUNDING.read_text(encoding="utf-8"))["fundingCaptions"]


def stage_card(payload: bytes, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with dest.open("xb") as stream:
            stream.write(payload)
    except FileExistsError:
        if dest.read_bytes() != payload:
            raise


def stage_cards(episode: dict) -> list[Path]:
    cards = episode["branding"]
    intro, outro = (ROOT / cards[key] for key in ("intro", "outro"))
    if cards.get("narration"):
        reference = runpy.run_path(str(CARD_REFERENCE))
        generate = reference["make_project_cards"]
        with TemporaryDirectory(prefix="dh-branding-cards-") as work, ZipFile(LOGO_ARCHIVE) as logos:
            generate.__globals__.update(PROJECT_OUT=Path(work), ASSETS=ROOT / "assets")
            generate(reference["data_url"]("image/svg+xml", logos.read(reference["LOGO"])))
            primary, subtitle = episode["title"].split(" – ", 1)
            artwork = (Path(work) / "vorspann.svg").read_text(encoding="utf-8")
            artwork = (artwork.replace("Millimeter war gestern", html.escape(primary))
                       .replace("Kameratechnik für präzisere Industrieroboter", html.escape(subtitle))
                       .replace("Owli-AI Videocast</text>", "Owli-AI Videocast · BSc Ingenieur-Informatik</text>"))
            stage_card(artwork.encode("utf-8"), intro)
            stage_card((Path(work) / "nachspann.svg").read_bytes(), outro)
        return [intro, outro, CARD_REFERENCE, LOGO_ARCHIVE, THM_LOGO, EU_FLAG, ROOT / cards["narration"], FUNDING]
    neutral = [EP / f"publishing-{name}.svg" for name in ("vorspann", "nachspann")]
    for source, dest in zip(neutral, (intro, outro), strict=True):
        stage_card(source.read_bytes(), dest)
    return [intro, outro, *neutral]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    for path, digest in EXPECTED.items():
        if sha256(path) != digest:
            raise ValueError(f"Different content at approved source {path}")
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE", "/usr/local/bin/chromium")
    manifest = args.manifest.resolve()
    episode = load_episode(manifest)
    intro, body, outro, total = _timing(episode)
    intro_ms, outro_ms, total_ms = (round(n * 1000 / FPS) for n in (intro, outro, total))
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cards = episode["branding"]
    card_sources = stage_cards(episode)
    narration = ROOT / cards["narration"] if cards.get("narration") else None
    props = prepare(manifest)
    sources = [*EXPECTED, manifest, EP / "publishing-master.py", MASTER.parent / "Master-Freigabe.json",
               ROOT / "video/package-lock.json", ROOT / "pipeline/owli_pipeline/postbranding.py",
               *(path for path in (ROOT / "video/src").rglob("*") if path.is_file()),
               *card_sources]
    settings = {
        "fps": FPS, "boundaries": [intro, body, outro, total],
        "chromium": subprocess.check_output([browser, "--version"], text=True).strip(),
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
    }
    inputs = render_inputs(ROOT, sources, settings)
    opening, closing, pause = (out / f"{name}.mp4" for name in ("vorspann", "nachspann", "pause"))
    for name, frame, count, target in (
        ("vorspann", 0, intro, opening), ("nachspann", outro, total - outro, closing),
    ):
        image = out / f"{name}.png"
        render_artifact(image, inputs, {"kind": "card", "frame": frame},
                        lambda path, frame=frame: still("OwliPodcast", props, path, browser, f"--frame={frame}", "--muted"))
        render_artifact(target, inputs, {"kind": "encode-card", "frames": count, "cardSha256": sha256(image)},
                        lambda path, image=image, count=count: encode_card(image, path, count))
    last = out / "schlussbild.png"
    render_artifact(last, inputs, {"kind": "last-frame"}, lambda path: ffmpeg(
        "-threads", "1", "-ss", "1139.9665", "-i", str(MASTER),
        "-frames:v", "1", "-threads:v", "1", "-update", "1", str(path)))
    render_artifact(pause, inputs, {"kind": "hold", "frames": outro - body, "cardSha256": sha256(last)},
                    lambda path: encode_card(last, path, outro - body))
    segments = [(opening, intro), (MASTER, body - intro), (pause, outro - body), (closing, total - outro)]
    video = out / "Denavit-Hartenberg-Publishing-DE.mp4"
    media_sources = [*sources, opening, closing, pause]
    render_artifact(video, render_inputs(ROOT, media_sources, settings), {"kind": "stream-copy"},
                    lambda target: join_branding(target, segments, AUDIO, intro_ms=intro_ms,
                                                 outro_ms=outro_ms, narration=narration, total_ms=total_ms),
                    confirm_inputs=lambda: render_inputs(ROOT, media_sources, settings))
    cues = read_subtitles(MASTER.with_suffix(".srt"), episode["durationMs"] / 1000)
    shifted = [{**cue, "startMs": cue["startMs"] + intro_ms, "endMs": cue["endMs"] + intro_ms} for cue in cues]
    if narration is not None:
        shifted.extend({**cue, "startMs": cue["startMs"] + outro_ms, "endMs": cue["endMs"] + outro_ms}
                       for cue in funding_cues())
    render_artifact(video.with_suffix(".srt"), inputs,
                    {"kind": "captions", "offsetMs": intro_ms, "outroMs": outro_ms},
                    lambda path: write_srt(shifted, path))

    def thumbnail(path: Path) -> None:
        with TemporaryDirectory(prefix="dh-artwork-") as work:
            crop = Path(work) / "crop.png"
            ffmpeg("-threads", "1", "-ss", f"{(FRAME - .001) / FPS:.6f}", "-i", str(MASTER),
                   "-vf", f"crop={CROP}", "-frames:v", "1", "-threads:v", "1", "-update", "1", str(crop))
            artwork = "data:image/png;base64," + base64.b64encode(crop.read_bytes()).decode("ascii")
            thumb_props = Path(work) / "props.json"
            thumb_props.write_text(json.dumps({**THUMBNAIL, "artwork": artwork}, ensure_ascii=False))
            still("OwliThumbnail", thumb_props, path, browser, "--image-format=jpeg", "--jpeg-quality=91")

    render_artifact(out / "thumbnail.jpg", inputs, {"kind": "thumbnail", "frame": FRAME, "crop": CROP}, thumbnail)


if __name__ == "__main__":
    main()
