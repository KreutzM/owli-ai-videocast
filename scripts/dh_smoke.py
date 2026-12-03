"""Render actual reference board frames and adversarial content-removal probes."""
import json
import os
import runpy
import subprocess
import sys
import tempfile
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from owli_pipeline.cli import prepare
from owli_pipeline.validation import ROOT, load_episode


def check_pixels(pixels):
    rgb = list(zip(pixels[::3], pixels[1::3], pixels[2::3]))
    assert len(rgb) == 960*540
    # The center band excludes heading, subtitle and explanatory footer.
    geometry = [rgb[y*960+x] for y in range(125, 350) for x in range(25, 410)]
    matrix = [rgb[y*960+x] for y in range(125, 350) for x in range(630, 925)]
    # Match the axis palette. Rescaled white glyphs have blue fringes
    # when the board expands into the former geometry column.
    palette = ((227, 107, 100), (66, 181, 139), (81, 154, 224))
    colors = sum(any(abs(r-red) <= 12 and abs(g-green) <= 12 and abs(b-blue) <= 12
                     for red,green,blue in palette) for r,g,b in geometry)
    white = sum(min(p) > 160 for p in matrix)
    dark_band = max(max(p) for p in rgb[960*457:])
    return white > 80, colors > 40, dark_band <= 80


def main():
    ep = ROOT / "episodes/industrierobotik-denavit-hartenberg/de/plan.py"
    manifest = runpy.run_path(str(ep))["build_manifest"](True)
    with tempfile.TemporaryDirectory(prefix="dh-smoke-") as directory:
        work = Path(directory)
        browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")

        def render(data, frame, name):
            props = work / f"{name}.json"
            props.write_text(json.dumps(data), encoding="utf-8")
            load_episode(props)
            output = work / f"{name}.png"
            subprocess.run(
                ["node_modules/.bin/remotion", "still", "src/index.ts", "OwliPodcast",
                 str(output), f"--props={props}", f"--frame={frame}",
                 *([f"--browser-executable={browser}"] if browser else [])],
                cwd=ROOT / "video", check=True,
            )
            return subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(output), "-vf", "scale=960:540",
                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            )

        signatures = []
        for frame in (0, 600, 825, 1500):
            pixels = render(manifest, frame, f"board-{frame}")
            result = check_pixels(pixels)
            print(f"Frame {frame}: matrix, geometry, subtitle={result}", flush=True)
            assert all(result), f"Board content or subtitle band missing at {frame}"
            signatures.append(pixels)
        assert len(set(signatures)) == len(signatures)

        for field in ("matrices", "frames"):
            negative = deepcopy(manifest)
            s = negative["scenes"][1]["mathBoard"]["steps"][0]
            s[field] = []
            if field == "frames":
                s["segments"] = []
            result = check_pixels(render(negative, 600, "without-"+field))
            assert not result[0 if field == "matrices" else 1], (field, result)
        # Burn a caption in the normally reserved area as a negative control.
        negative = deepcopy(manifest)
        negative.update(burnCaptions=True, captions=[{"startMs": 0, "endMs": 1000, "text": "Test"}])
        assert not check_pixels(render(negative, 0, "caption"))[2]
        print("DH board positive/negative render controls passed")

        assets = ROOT / "data/scene-assets"
        assets.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="dh-cad-", dir=assets) as folder:
            cad_dir = Path(folder)
            subprocess.run([sys.executable, str(ep), "--cad-reference", "--output-dir", str(cad_dir)], check=True)
            subprocess.run(["node", "episodes/industrierobotik-grundlagen/de/modelle.mjs"], cwd=ROOT, check=True,
                           env={**os.environ, "ROBOTIK_OUT": str(cad_dir)})
            source = cad_dir / "episode-cad-referenz.json"
            cad = load_episode(source)
            cad["variant"] = "smoke-" + sha256(str(cad_dir).encode()).hexdigest()[:12]
            source.write_text(json.dumps(cad), encoding="utf-8")
            staged = json.loads(prepare(source).read_text(encoding="utf-8"))
            images = []
            for n in (0, 120, 240):
                pixels = render(staged, n, f"cad-{n}")
                assert check_pixels(pixels)[0], "CAD TCP matrix missing"
                assert check_pixels(pixels)[2], "CAD subtitle band occupied"
                rgb = list(zip(pixels[::3], pixels[1::3], pixels[2::3]))
                panel = [rgb[y*960+x] for y in range(125, 350) for x in range(40, 410)]
                assert sum(r > 100 and r-g > 25 and r-b > 35 for r,g,b in panel) > 100, "CAD model missing"
                images.append(pixels)
            assert len(set(images)) == 3, "CAD/reference pose did not change"
            print("CAD + TCP matrix at three times rendered")
            final_motion = cad_dir / "final-motion"
            subprocess.run([sys.executable, str(ep.with_name("production.py")), "--assets", str(final_motion)],
                           check=True)
            subprocess.run(["node", "--experimental-strip-types", "video/scripts/check-dh-final-motion.mjs",
                            str(final_motion / "episode-visuelle-animatic.json")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
