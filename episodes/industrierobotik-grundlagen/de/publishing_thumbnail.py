"""Render the series thumbnail using a crop of the approved film's opening animation."""

import argparse
import base64
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from owli_pipeline.postbranding import ffmpeg
from owli_pipeline.render_provenance import render_artifact, render_inputs
from publishing_assemble import ROOT, SOURCE, verify_sources

FRAME = 240
CROP = "504:570:346:186"
PROPS = {
    "projectName": "Industrierobotik", "projectNameFontSize": 64,
    "lines": ["Von sechs Achsen", "zur Bewegung"],
    "series": "Owli-AI Videocasts", "languageLabel": "DE",
    "artworkAlt": "Oranges ABB-Robotermodell hebt ein gelbes Werkstück an.",
    "artworkLabel": "ABB IRB 2400", "contain": False, "accent": "#007569",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    output = parser.parse_args().out.resolve()
    verify_sources()
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE", "/usr/local/bin/chromium")
    inputs = render_inputs(ROOT, [SOURCE, Path(__file__).resolve(), ROOT / "video/src/thumbnail.tsx",
                                  ROOT / "video/package-lock.json"], {"browser": browser})

    def render(path: Path) -> None:
        with TemporaryDirectory() as work:
            crop = Path(work) / "crop.png"
            ffmpeg("-threads", "1", "-filter_threads", "1", "-ss", str(FRAME / 30), "-i", str(SOURCE),
                   "-vf", f"crop={CROP}", "-frames:v", "1", "-threads:v", "1", "-update", "1", str(crop))
            artwork = "data:image/png;base64," + base64.b64encode(crop.read_bytes()).decode("ascii")
            props = Path(work) / "props.json"
            props.write_text(json.dumps({**PROPS, "artwork": artwork}, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                ["node_modules/.bin/remotion", "still", "src/index.ts", "OwliThumbnail", str(path),
                 f"--props={props}", "--image-format=jpeg", "--jpeg-quality=91",
                 f"--browser-executable={browser}", "--log=error"], cwd=ROOT / "video", check=True,
            )

    render_artifact(output, inputs, {"sourceFrame": FRAME, "crop": CROP, "props": PROPS}, render)


if __name__ == "__main__":
    main()
