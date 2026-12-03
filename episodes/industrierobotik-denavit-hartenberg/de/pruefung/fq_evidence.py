"""Extract paired review frames and movement strips from the six DH corrections clips."""

import argparse
import json
import subprocess
from pathlib import Path

# The first frame of each comparative clip is on the 30 fps master clock.
SAMPLES = (
    ("Normalen-Konstruktion", 12570, 12600, "FQ-02  07m00.000  Konstruktion"),
    ("Normalen-Loesung", 13005, 13068, "FQ-02  07m15.600  Ergebnis"),
    ("Winkel-q1", 20970, 21006, "FQ-01/03  11m40.200  Aktuelles q1"),
    ("Winkel-q2", 21645, 21674, "FQ-01/03  12m02.467  Aktuelles q2"),
    ("Ziel-q1", 21165, 21234, "FQ-01/03  11m47.800  Ziel q1"),
    ("Ziel-q2", 21960, 22020, "FQ-01/03  12m14.000  Ziel q2"),
)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-n", *map(str, args)], check=True)


def frame_at(movie, frame, target):
    # Seek just below the exact fraction to select the same sample on both fps clocks.
    timestamp = max(0, frame / 30 - .0001)
    ffmpeg("-ss", f"{timestamp:.6f}", "-threads", "2", "-i", movie,
           "-frames:v", "1", "-update", "1", target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("clips", type=Path)
    args = parser.parse_args()
    details = args.clips / "Details"
    details.mkdir(exist_ok=False)
    catalogue = []
    for i, (name, start, frame, label) in enumerate(SAMPLES, 1):
        clip = args.clips / f"{name}.mp4"
        prior = details / f"{name}-vorher.png"
        updated = details / f"{name}-nachher.png"
        frame_at(args.before, frame, prior)
        frame_at(clip, frame-start, updated)
        ffmpeg("-i", updated, "-vf", "scale=1280:720", "-frames:v", "1", "-update", "1",
               details / f"{name}-nachher-720p.png")
        for version, path, side in (("Vorher", prior, 0), ("Nachher", updated, 1)):
            text = f"{version}   {label}"
            ffmpeg("-i", path, "-vf",
                   f"scale=800:450,pad=800:483:0:33:color=0x102331,drawtext=text='{text}':"
                   "x=12:y=6:fontsize=19:fontcolor=white",
                   "-frames:v", "1", "-update", "1", details / f"tile-{i*2-1+side:02d}.png")
        ffmpeg("-i", clip, "-filter_threads", "1", "-vf",
               "select='not(mod(n,15))',scale=320:180,tile=3x2:padding=4:margin=4",
               "-frames:v", "1", "-update", "1", details / f"{name}-Bewegungsfolge.jpg")
        catalogue.append({"clip": clip.name, "firstFrame": start, "comparisonFrame": frame, "label": label})
    ffmpeg("-start_number", "1", "-i", details / "tile-%02d.png",
           "-vf", "tile=2x6:padding=6:margin=6", "-frames:v", "1", "-q:v", "2", "-update", "1",
           args.clips / "Vorher-Nachher-Kontaktbogen.jpg")
    (details / "Katalog.json").write_text(json.dumps(catalogue, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
