"""Render the isolated, silent matrix study with the existing provenance contract."""

import argparse
import os
import subprocess
from pathlib import Path

from owli_pipeline.cli import prepare
from owli_pipeline.render_provenance import render_artifact, render_inputs
from owli_pipeline.validation import ROOT, load_episode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.manifest.resolve()
    data = load_episode(source)
    if data["variant"] != "produkt-studie" or data.get("audio") or any(s.get("asset") for s in data["scenes"]):
        parser.error("Expected the silent product study without external media")
    props = prepare(source)
    video = ROOT / "video"
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
    if not browser:
        parser.error("Set REMOTION_BROWSER_EXECUTABLE to a local Chrome or Chromium executable")
    settings = {
        "composition": "OwliPodcast",
        "browserExecutable": str(Path(browser).resolve()),
        "browser": subprocess.check_output([browser, "--version"], text=True).strip(),
        "node": subprocess.check_output(["node", "--version"], text=True).strip(),
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
        "width": 1920,
        "height": 1080,
        "fps": 30,
    }
    flags = ["--gl=swangle", "--codec=h264", "--crf=18", "--x264-preset=fast", "--concurrency=2", "--log=warn"]
    paths = [source, props, ROOT / "schemas/episode.schema.json", ROOT / "uv.lock",
             video / "tsconfig.json", *video.glob("package*.json"), *video.glob("remotion.config.*"),
             *ROOT.glob("pipeline/owli_pipeline/*.py"), *Path(__file__).parent.glob("*.py"),
             *(path for path in (video / "src").rglob("*") if path.is_file())]

    def snapshot():
        return render_inputs(ROOT, paths, settings)

    def render(target):
        subprocess.run(["node_modules/.bin/remotion", "render", "src/index.ts", settings["composition"],
                        str(target), f"--props={props}", f"--browser-executable={browser}", *flags],
                       check=True, cwd=video)

    output = args.output.resolve()
    render_artifact(output, snapshot(), {"kind": "render", "arguments": flags}, render, snapshot)
    print(output)


if __name__ == "__main__":
    main()
