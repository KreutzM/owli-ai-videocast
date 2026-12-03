"""Shared Remotion command and provenance for an isolated review variant."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from owli_pipeline.render_provenance import render_artifact, render_inputs, verify_render

EPISODE = Path(__file__).resolve().parent
ROOT = EPISODE.parents[2]
SLUG = "industrierobotik-grundlagen-de"


class ReviewRenderer:
    def __init__(self, variant: str):
        if not re.fullmatch(r"[a-z0-9-]+", variant):
            raise ValueError(f"Invalid review variant: {variant}")
        renderer = os.environ.get("OWLI_RENDER_GL") or "swangle"
        if renderer not in {"angle-egl", "swangle"}:
            raise ValueError("OWLI_RENDER_GL must be angle-egl or swangle")
        self.variant = variant
        self.props = ROOT / f"data/manifests/{SLUG}.{variant}.json"
        self.subtitle = ROOT / f"data/captions/{SLUG}.{variant}.srt"
        self.manifest = json.loads(self.props.read_text(encoding="utf-8"))
        self.browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE") or shutil.which("chromium")
        self.video = ROOT / "video"
        self.assets = {self.video / "public" / scene["asset"] for scene in self.manifest["scenes"] if scene.get("asset")}
        self.audio = self.video / "public" / self.manifest["audio"]
        self.settings = {"composition": "OwliPodcast", "width": 1920, "height": 1080, "fps": 30, "gl": renderer,
                         "node": self.version("node", "--version"), "ffmpeg": self.version("ffmpeg", "-version"),
                         "browser": self.version(self.browser, "--version") if self.browser else "Remotion default"}
        self.settings["browserExecutable"] = str(Path(self.browser).resolve()) if self.browser else None

    @staticmethod
    def version(*command):
        return subprocess.check_output(command, text=True).splitlines()[0]

    def snapshot(self):
        # Read the bytes from the working tree and the staged media, including dirty and untracked render sources.
        paths = {self.props, self.subtitle, self.audio, *self.assets,
                 *self.video.glob("package*.json"), self.video / "tsconfig.json",
                 self.video / "remotion.config.ts",
                 ROOT / "schemas/episode.schema.json",
                 ROOT / "assets/models/abb-irb2400/abb-irb2400.urdf"}
        paths.update(path for path in (self.video / "src").rglob("*") if path.is_file())
        paths.update(path for path in EPISODE.iterdir() if path.suffix in {".py", ".mjs"})
        paths.update(ROOT.glob("pipeline/owli_pipeline/*.py"))
        paths.update(path for path in (ROOT / "assets/models/abb-irb2400/meshes").iterdir() if path.is_file())
        authored = ROOT / f"data/scene-assets/industrierobotik-{self.variant}"
        paths.update(path for path in (authored / f"episode-{self.variant}.json", authored / "plan.json") if path.is_file())
        return render_inputs(ROOT, paths, self.settings)

    def prepare(self, target, job, produce):
        return render_artifact(target, self.snapshot(), job, produce, self.snapshot)

    def verify(self, target, job, inputs=None):
        return verify_render(target, inputs if inputs is not None else self.snapshot(), job)

    def render(self, target, kind, arguments, *, timing=None, log=None):
        job = {"kind": kind, "arguments": list(arguments)}

        def produce(output):
            command = ["node_modules/.bin/remotion", kind, "src/index.ts", self.settings["composition"],
                       str(output), f"--props={self.props}", f"--gl={self.settings['gl']}", "--log=warn", *arguments]
            if self.browser:
                command.append(f"--browser-executable={self.browser}")
            if timing:
                command = ["/usr/bin/time", "-v", "-o", str(timing), *command]
            if log:
                run_log = log
                attempt = 1
                while run_log.exists():
                    attempt += 1
                    run_log = log.with_name(f"{log.stem}-versuch-{attempt}{log.suffix}")
                with run_log.open("x", encoding="utf-8") as progress:
                    subprocess.run(command, cwd=self.video, check=True, stdout=progress, stderr=subprocess.STDOUT)
            else:
                subprocess.run(command, cwd=self.video, check=True)

        return self.prepare(target, job, produce)
