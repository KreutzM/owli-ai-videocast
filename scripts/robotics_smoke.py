"""Short isolated end-to-end IRB render smoke; run from any working directory."""
import json
import os
import runpy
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
        subprocess.run(["node", str(EP/"modelle.mjs")], cwd=ROOT, check=True,
                       env={**os.environ, "ROBOTIK_OUT": str(work), "ROBOTIK_SCENE": "trajectory"})
        plan = json.loads((work/"plan.json").read_text(encoding="utf-8"))
        comparison_motion = runpy.run_path(str(EP/"manifest.py"))["comparison_motion"]
        comparison = {**plan["comparison"], "motion": comparison_motion(plan, 15000)}
        model = work/"intro.glb"
        assert model.read_bytes()[:4] == b"glTF"
        slug = work.name.replace("_", "-").lower()
        episode = work/"episode.json"
        episode.write_text(json.dumps({
            "version": 1, "id": slug, "language": "de", "title": "IRB smoke",
            "durationMs": 900, "audio": None, "burnCaptions": False,
            "reserveSubtitleSpace": True,
            "captions": [{"startMs": 0, "endMs": 900, "text": "Separater Untertitel"}],
            "scenes": [{"id": "probe", "type": "model", "heading": "IRB",
                        "layout": "teaching", "startMs": 0, "endMs": 300,
                        "annotations": [{"text": "Lehrszene", "x": 4, "y": 2, "startMs": 0,
                                         "endMs": 300, "style": "label"},
                                        {"text": "Fußtext", "x": 4, "y": 86, "startMs": 0,
                                         "endMs": 300, "style": "note"}],
                        "asset": str(model.relative_to(ROOT)),
                        "modelPlayback": {"startMs": 8000, "endMs": 8299}},
                       {"id": "compare", "type": "model", "heading": "PTP/LIN/CIRC",
                        "layout": "teaching", "startMs": 300, "endMs": 600,
                        "asset": str((work/"trajectory.glb").relative_to(ROOT)),
                        "pathComparison": comparison,
                        "modelPlayback": {"startMs": 5000, "endMs": 5299}},
                       {"id": "joint-traces", "type": "model", "heading": "Gelenkverläufe",
                        "layout": "teaching", "startMs": 600, "endMs": 900,
                        "asset": str((work/"trajectory.glb").relative_to(ROOT)),
                        "pathComparison": comparison,
                        "modelPlayback": {"startMs": 7500, "endMs": 7799}}]
        }), encoding="utf-8")
        props = prepare(episode)
        output = work/"test.mp4"
        browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
        subprocess.run(["node_modules/.bin/remotion", "render", "src/index.ts", "OwliPodcast",
                        str(output), f"--props={props}", "--codec=h264", "--concurrency=1",
                        "--gl=swangle", *([f"--browser-executable={browser}"] if browser else [])],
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
        # The robot is confined to the canvas; the teaching header/footer is separate.
        for start, stop in ((0, 26), (129, 180)):
            region = pixels[start*320*3:stop*320*3]
            assert not any(r > 80 and r > 1.18*g and g > 1.12*b
                           for r, g, b in zip(region[::3], region[1::3], region[2::3]))
        subtitle_band = pixels[155*320*3:]
        assert all(max(channel) - min(channel) <= 2 for channel in
                   (subtitle_band[::3], subtitle_band[1::3], subtitle_band[2::3]))
        comparison = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", "0.3", "-i", str(output), "-frames:v", "1",
            "-vf", "scale=320:180", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ])
        assert len(comparison) == 320*180*3
        # The common-scale path graphics contain cyan and amber lines beneath the model.
        band = comparison[94*320*3:126*320*3]
        cyan = sum(g > 120 and b > 120 and g > 1.2*r
                   for r, g, b in zip(band[::3], band[1::3], band[2::3]))
        amber = sum(r > 150 and g > 100 and r > 1.3*b
                    for r, g, b in zip(band[::3], band[1::3], band[2::3]))
        assert cyan > 5 and amber > 5, (cyan, amber)
        chart = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", "0.6", "-i", str(output), "-frames:v", "1",
            "-vf", "scale=320:180", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
        ])
        assert len(chart) == 320*180*3
        graph_band = chart[102*320*3:115*320*3]
        graph_marks = sum(g > 120 and b > 120 and g > 1.2*r
                          for r, g, b in zip(graph_band[::3], graph_band[1::3], graph_band[2::3]))
        assert graph_marks > 5, f"No visible cyan joint traces ({graph_marks})"
        assert graph_band != comparison[102*320*3:115*320*3]
        print(f"IRB GLB, Python/Three FK, text bands, paths and joint traces rendered ({warm} warm pixels).")


if __name__ == "__main__":
    main()
