"""Local Remotion stills for publishing packages."""

import base64
import json
import os
import subprocess
from pathlib import Path

from .validation import ROOT, resolve_asset


def render_thumbnail(metadata: dict, output: Path) -> None:
    design = metadata.get("thumbnail")
    if not design:
        raise ValueError("Specify --thumbnail or add a thumbnail design to the publishing metadata")
    source = resolve_asset(design["asset"])
    mime = "image/png" if source.suffix.lower() == ".png" else "image/jpeg"
    artwork = base64.b64encode(source.read_bytes()).decode("ascii")
    props = {
        "projectName": design["projectName"],
        "lines": design["lines"],
        "series": "Owli-AI Videocasts",
        "languageLabel": metadata["language"].upper(),
        "artwork": f"data:{mime};base64,{artwork}",
        "artworkAlt": design["alt"],
        "artworkLabel": design["label"],
        "contain": design.get("contain", False),
        "accent": design["accent"],
    }
    props_path = output.parent / "thumbnail-props.json"
    props_path.write_text(json.dumps(props), encoding="utf-8")
    browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
    if not browser:
        raise ValueError("Set REMOTION_BROWSER_EXECUTABLE to an installed Chromium/Chrome binary")
    subprocess.run(
        [
            "node_modules/.bin/remotion", "still", "src/index.ts", "OwliThumbnail",
            str(output.resolve()), f"--props={props_path.resolve()}", "--image-format=jpeg",
            "--jpeg-quality=91", f"--browser-executable={browser}", "--log=error",
        ],
        cwd=ROOT / "video", check=True,
    )
