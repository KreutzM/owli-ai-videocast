"""Render an isolated DH visual reference with the existing provenance contract."""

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
    parser.add_argument("--gl", choices=["swangle", "angle-egl"], default="swangle")
    parser.add_argument("--frames", help="Optional Remotion frame interval for a short reference")
    args = parser.parse_args()
    source = args.manifest.resolve()
    data = load_episode(source)
    if (data["id"] != "industrierobotik-denavit-hartenberg"
            or data.get("variant") not in {"produkt-studie", "demonstrator"}
            or data.get("audio") or data.get("branding") or data.get("captions") or data.get("alignmentSha256")):
        parser.error("Expected a silent DH reference manifest")
    props = prepare(source)
    staged = load_episode(props)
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
    flags = [f"--gl={args.gl}", "--codec=h264", "--crf=18", "--x264-preset=fast", "--concurrency=2", "--log=warn"]
    paths = [source, props, ROOT / "schemas/episode.schema.json", ROOT / "uv.lock",
             video / "tsconfig.json", *video.glob("package*.json"), *video.glob("remotion.config.*"),
             *ROOT.glob("pipeline/owli_pipeline/*.py"), *Path(__file__).parent.glob("*.py"),
             *(path for path in (video / "src").rglob("*") if path.is_file())]

    if args.frames:
        flags.append(f"--frames={args.frames}")
    paths.extend(video / "public" / scene["asset"] for scene in staged["scenes"] if scene.get("asset"))
    if data["variant"] == "demonstrator":
        paths.extend([source.with_name("plan.json"),
                      *(ROOT / "assets/models/abb-irb2400").rglob("*"),
                      *ROOT.glob("episodes/industrierobotik-grundlagen/de/*.mjs")])
        paths = [path for path in paths if not path.is_dir()]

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
