"""Einstiegsvariante mit koordinierter Zustellung und gerader Scanbahn."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = "data/scene-assets/kreutzer-dissertation/roboterfahrt-scanner-anfang.glb"


if __name__ == "__main__":
    source = HERE.parent / "arbeitsabstand" / "episode.json"
    episode = json.loads(source.read_text(encoding="utf-8"))
    episode["variant"] = "roboterfahrt"
    opening = next(scene for scene in episode["scenes"] if scene["id"] == "zelle-soll-ist")
    opening["asset"] = ASSET
    (HERE / "episode.json").write_text(
        json.dumps(episode, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
