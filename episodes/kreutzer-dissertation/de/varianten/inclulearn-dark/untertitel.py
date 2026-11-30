"""Setzt die freigegebenen Untertitel auf die Zeitachse der Dark-Mode-Fassung."""

import argparse
import json
from pathlib import Path
from textwrap import fill

from owli_pipeline.publishing import read_subtitles
from owli_pipeline.subtitles import write_srt

RENDERS = Path("data/renders/kreutzer-dissertation")
BASE_STEM = "Millimeter-war-gestern-DE"
MANIFEST = Path(__file__).with_name("episode.json")
PROJECT_REFERENCE = Path("episodes/04-projekt-vorstellung-inclulearn-ai/de/publishing.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vorschau", action="store_true")
    parser.add_argument("--projektbranding", action="store_true")
    args = parser.parse_args()
    stem = f"{BASE_STEM}-IncluLearn-Dark"
    manifest = MANIFEST
    if args.projektbranding:
        stem += "-Projektbranding"
        manifest = MANIFEST.parent.with_name("inclulearn-dark-projektbranding") / "episode.json"
    if args.vorschau:
        stem += "-Vorschau"
    duration_ms = json.loads(manifest.read_text(encoding="utf-8"))["durationMs"]
    podcast = read_subtitles(RENDERS / f"{BASE_STEM}-Roboterfahrt.srt", duration_ms / 1000)
    timeline_path = RENDERS / "arbeit" / f"{stem}.tonsegmente.json"
    segments = json.loads(timeline_path.read_text(encoding="utf-8"))
    result = []
    for segment in segments:
        offset = segment["offsetMs"]
        source = podcast
        if segment.get("source") == "funding":
            captions = json.loads(PROJECT_REFERENCE.read_text(encoding="utf-8"))["fundingCaptions"]
            source = [
                {**cue, "text": fill(cue["text"], width=42, break_on_hyphens=False)}
                for cue in captions
            ]
        for cue in source:
            start, end = cue["startMs"], cue["endMs"]
            if segment["startMs"] <= start < end <= segment["endMs"]:
                result.append({**cue, "startMs": start + offset, "endMs": end + offset})
    target = RENDERS / f"{stem}.srt"
    write_srt(result, target)
    print(target)


if __name__ == "__main__":
    main()
