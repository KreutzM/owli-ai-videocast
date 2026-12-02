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
        signatures = []
        for frame in (0, 600, 825, 1500):
            output = work / f"board-{frame}.png"
            subprocess.run(
                ["node_modules/.bin/remotion", "still", "src/index.ts", "OwliPodcast",
                 str(output), f"--props={props}", f"--frame={frame}",
                 *([f"--browser-executable={browser}"] if browser else [])],
                cwd=ROOT / "video", check=True,
            )
            pixels = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(output), "-vf", "scale=960:540",
                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            )
            assert len(pixels) == 960*540*3
            # At 320 px width, thin mathematical glyphs disappear during resampling.
            # Check the larger image for the actual cyan header, bright glyphs and
            # contrast in the teaching area, not merely a nonempty image file.
            rgb = list(zip(pixels[::3], pixels[1::3], pixels[2::3]))
            top = rgb[:960*450]
            white = sum(min(p) > 160 for p in top)
            cyan = sum(g > 120 and b > 140 and g-r > 35 and b-r > 35 for r,g,b in top)
            dark_band = max(max(p) for p in rgb[960*457:])
            print(f"Frame {frame}: white={white}, cyan={cyan}, band max={dark_band}", flush=True)
            assert white > 200 and cyan > 100, f"Missing math board content at frame {frame}"
            assert dark_band <= 80, f"Content in subtitle band at frame {frame}"
            signatures.append(pixels)
        assert len(set(signatures)) == len(signatures), "Distinct teaching beats must change the picture"
        print("Four DH board stills rendered and subtitle band checked")


if __name__ == "__main__":
    main()
