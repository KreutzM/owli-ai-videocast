"""Short isolated end-to-end IRB render smoke; run from any working directory."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from owli_pipeline.cli import prepare
from owli_pipeline.validation import ROOT

EP = ROOT / "episodes/industrierobotik-grundlagen/de"


def main():
    directory = ROOT / "data/scene-assets"
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="robotik-smoke-", dir=directory) as tmp:
        work = Path(tmp)
        subprocess.run([sys.executable, str(EP/"plan.py"), "--output-dir", str(work)],
                       cwd=ROOT, check=True)
        subprocess.run(["node", str(EP/"modelle.mjs")], cwd=ROOT, check=True,
                       env={**os.environ, "ROBOTIK_OUT": str(work), "ROBOTIK_SCENE": "intro"})
        model = work/"intro.glb"
        assert model.read_bytes()[:4] == b"glTF"
        slug = work.name.replace("_", "-").lower()
        episode = work/"episode.json"
        episode.write_text(json.dumps({
            "version": 1, "id": slug, "language": "de", "title": "IRB smoke",
            "durationMs": 300, "audio": None, "burnCaptions": False,
            "scenes": [{"id": "probe", "type": "model", "heading": "IRB",
                        "layout": "full-bleed", "startMs": 0, "endMs": 300,
                        "asset": str(model.relative_to(ROOT)),
                        "modelPlayback": {"startMs": 8000, "endMs": 8299}}]
        }), encoding="utf-8")
        props = prepare(episode)
        output = work/"test.mp4"
        browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
        subprocess.run(["node_modules/.bin/remotion", "render", "src/index.ts", "OwliPodcast",
                        str(output), f"--props={props}", "--codec=h264", "--concurrency=1",
                        "--gl=swiftshader", *([f"--browser-executable={browser}"] if browser else [])],
                       cwd=ROOT/"video", check=True)
        streams = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(output)]
        ))["streams"]
        video = next(s for s in streams if s["codec_type"] == "video")
        assert (video["codec_name"], video["width"], video["height"], video["r_frame_rate"]) == (
            "h264", 1920, 1080, "30/1")
        # A non-black frame with warm robot pixels, rather than only a blank blue canvas.
        pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output),
                                          "-frames:v", "1", "-vf", "scale=320:180",
                                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
        assert len(pixels) == 320*180*3
        warm = sum(r > 80 and r > 1.18*g and g > 1.12*b
                   for r, g, b in zip(pixels[::3], pixels[1::3], pixels[2::3]))
        assert warm > 25, f"No visible orange robot pixels ({warm})"
        print(f"IRB GLB, Python/Three FK agreement and 3D rendering verified ({warm} warm pixels).")


if __name__ == "__main__":
    main()
