"""Setzt die freigegebenen Untertitel auf die Zeitachse der Dark-Mode-Fassung."""

import argparse
import json
from pathlib import Path

from owli_pipeline.publishing import read_subtitles
from owli_pipeline.subtitles import write_srt

RENDERS = Path("data/renders/kreutzer-dissertation")
BASE_STEM = "Millimeter-war-gestern-DE"
MANIFEST = Path(__file__).with_name("episode.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vorschau", action="store_true")
    args = parser.parse_args()
    stem = f"{BASE_STEM}-IncluLearn-Dark" + ("-Vorschau" if args.vorschau else "")
    duration_ms = json.loads(MANIFEST.read_text(encoding="utf-8"))["durationMs"]
    source = read_subtitles(RENDERS / f"{BASE_STEM}-Roboterfahrt.srt", duration_ms / 1000)
    timeline_path = RENDERS / "arbeit" / f"{stem}.tonsegmente.json"
    segments = json.loads(timeline_path.read_text(encoding="utf-8"))
    result = []
    for segment in segments:
        offset = segment["offsetMs"]
        for cue in source:
            start, end = cue["startMs"], cue["endMs"]
            if segment["startMs"] <= start < end <= segment["endMs"]:
                result.append({**cue, "startMs": start + offset, "endMs": end + offset})
    target = RENDERS / f"{stem}.srt"
    write_srt(result, target)
    print(target)


if __name__ == "__main__":
    main()
