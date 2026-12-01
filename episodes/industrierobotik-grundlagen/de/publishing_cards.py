"""Render only the dissertation-style branding cards for the approved robotics film."""

import argparse
import json
import os
import runpy
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from owli_pipeline.cli import prepare
from owli_pipeline.postbranding import encode_card
from owli_pipeline.publishing import _timing
from owli_pipeline.validation import ROOT, load_episode

MANIFEST = Path(__file__).with_name("publishing-projektbranding-episode.json")
REFERENCE = ROOT / "episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/tafeln.py"
ARCHIVE = ROOT / "assets/branding/IncluLearn_ai_LogoSet_Light_Dark_V7_komplett.zip"


def prepare_svgs(episode: dict) -> None:
    reference = runpy.run_path(str(REFERENCE))
    render = reference["make_project_cards"]
    with TemporaryDirectory() as work, ZipFile(ARCHIVE) as logos:
        render.__globals__["PROJECT_OUT"] = Path(work)
        render(reference["data_url"]("image/svg+xml", logos.read(reference["LOGO"])))
        for key, name in (("intro", "vorspann.svg"), ("outro", "nachspann.svg")):
            svg = (Path(work) / name).read_text(encoding="utf-8")
            if key == "intro":
                svg = (svg.replace("Millimeter war gestern", "Industrierobotik")
                       .replace("Kameratechnik für präzisere Industrieroboter", "Von sechs Achsen zur Bewegung")
                       .replace("Owli-AI Videocast</text>", "Owli-AI Videocast · BSc Ingenieur-Informatik</text>"))
            dest = ROOT / episode["branding"][key]
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                with dest.open("x", encoding="utf-8") as file:
                    file.write(svg)
            except FileExistsError:
                if dest.read_text(encoding="utf-8") != svg:
                    raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New directory for the encoded branding cards")
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True)
    episode = load_episode(MANIFEST)
    prepare_svgs(episode)
    intro, _, outro, total = _timing(episode)
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE", "/usr/local/bin/chromium")
    # This composition is only sampled on the two static cards. No course GLB is needed.
    card_manifest = {**episode, "variant": "publishing-tafeln", "scenes": [
        {"id": "stand-in", "type": "title", "heading": episode["title"],
         "startMs": 0, "endMs": episode["durationMs"]},
    ]}
    local_manifest = out / "cards.json"
    local_manifest.write_text(json.dumps(card_manifest, ensure_ascii=False), encoding="utf-8")
    props = prepare(local_manifest)
    for name, frame, count in (("vorspann", 0, intro), ("nachspann", outro, total - outro)):
        image = out / f"{name}.png"
        subprocess.run(["node_modules/.bin/remotion", "still", "src/index.ts", "OwliPodcast",
                        str(image), f"--props={props}", f"--frame={frame}", "--muted",
                        f"--browser-executable={browser}", "--log=error"], cwd=ROOT / "video", check=True)
        encode_card(image, out / f"{name}.mp4", count)


if __name__ == "__main__":
    main()
