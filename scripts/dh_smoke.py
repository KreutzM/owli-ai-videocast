"""Render actual reference board frames on the existing Remotion composition."""
import json
import os
import runpy
import subprocess
import tempfile
from pathlib import Path

from owli_pipeline.validation import ROOT, load_episode


def main():
    ep = ROOT / "episodes/industrierobotik-denavit-hartenberg/de/plan.py"
    manifest = runpy.run_path(str(ep))["build_manifest"](True)
    with tempfile.TemporaryDirectory(prefix="dh-smoke-") as directory:
        work = Path(directory)
        props = work / "props.json"
        props.write_text(json.dumps(manifest), encoding="utf-8")
        load_episode(props)
        browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
        for frame in (0, 600, 825, 1500):
            output = work / f"board-{frame}.png"
            subprocess.run(
                ["node_modules/.bin/remotion", "still", "src/index.ts", "OwliPodcast",
                 str(output), f"--props={props}", f"--frame={frame}",
                 *([f"--browser-executable={browser}"] if browser else [])],
                cwd=ROOT / "video", check=True,
            )
            pixels = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(output), "-vf", "scale=320:180",
                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            )
            assert len(pixels) == 320*180*3
            # Verify nontrivial content in the teaching area and a dark subtitle zone.
            rgb = list(zip(pixels[::3], pixels[1::3], pixels[2::3]))
            assert sum(r > 160 and g > 160 and b > 160 for r,g,b in rgb[:320*151]) > 50
            assert not any(max(p) > 80 for p in rgb[320*153:])
        print("Four DH board stills rendered and subtitle band checked")


if __name__ == "__main__":
    main()
