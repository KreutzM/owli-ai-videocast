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
    parser.add_argument("--preview", action="store_true", help="Render 1280×720 at 15 fps")
    parser.add_argument("--evidence", action="append", type=Path, default=[],
                        help="Additional approved input file to include in the fingerprint")
    args = parser.parse_args()
    source = args.manifest.resolve()
    data = load_episode(source)
    if (data["id"] != "industrierobotik-denavit-hartenberg"
            or data.get("variant") not in {"produkt-studie", "demonstrator", "visuelle-animatic", "review-1", "review-final"}
            or data.get("branding") or data.get("burnCaptions") is not False):
        parser.error("Expected an isolated DH review manifest")
    if data["variant"] in {"review-1", "review-final"}:
        if not data.get("audio") or not data.get("captions"):
            parser.error("An audio review requires aligned audio and separate captions")
    elif data.get("audio") or data.get("captions") or data.get("alignmentSha256"):
        parser.error("Expected an unvoiced visual reference")
    props = prepare(source)
    staged = load_episode(props)
    video = ROOT / "video"
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
    if not browser:
        parser.error("Set REMOTION_BROWSER_EXECUTABLE to a local Chrome or Chromium executable")
    fps = 6 if args.preview and data["variant"] == "visuelle-animatic" else 15 if args.preview else 30
    settings = {
        "composition": "OwliPodcastPreview" if args.preview else "OwliPodcast",
        "browserExecutable": str(Path(browser).resolve()),
        "browser": subprocess.check_output([browser, "--version"], text=True).strip(),
        "node": subprocess.check_output(["node", "--version"], text=True).strip(),
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
        "width": 1280 if args.preview else 1920,
        "height": 720 if args.preview else 1080,
        "fps": fps,
    }
    flags = [f"--gl={args.gl}", "--codec=h264", "--crf=18", "--x264-preset=fast", "--concurrency=2", "--log=warn"]
    paths = [source, props, ROOT / "schemas/episode.schema.json", ROOT / "uv.lock",
             video / "tsconfig.json", *video.glob("package*.json"), *video.glob("remotion.config.*"),
             *ROOT.glob("pipeline/owli_pipeline/*.py"), *Path(__file__).parent.glob("*.py"),
             *(path for path in (video / "src").rglob("*") if path.is_file())]

    paths.extend(path.resolve() for path in args.evidence)
    if args.preview:
        flags.extend(["--scale=0.6666666666666666", "--image-format=jpeg"])
    if fps == 6:
        flags.extend(["--fps=6", f"--duration={data['durationMs']*fps//1000}"])
    if staged.get("audio"):
        raw_audio = ROOT / data["audio"]
        staged_srt = ROOT / "data/captions" / (props.stem + ".srt")
        paths.extend([raw_audio, video / "public" / staged["audio"], staged_srt,
                      *(raw_audio.parent / file for file in ("anchors.json", "captions.json", "timeline.json"))])
        flags.append("--audio-codec=aac")
    if args.frames:
        flags.append(f"--frames={args.frames}")
    paths.extend(video / "public" / scene["asset"] for scene in staged["scenes"] if scene.get("asset"))
    if any(s.get("asset") for s in staged["scenes"]):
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
