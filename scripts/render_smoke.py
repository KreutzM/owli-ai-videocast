"""Run with uv run --locked python scripts/render_smoke.py from the repository root."""

import json
import os
import subprocess
import tempfile
from array import array
from pathlib import Path

from owli_pipeline.cli import prepare
from owli_pipeline.validation import ROOT


def main():
    audio_dir = ROOT / "data/audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="smoke-", dir=audio_dir) as tmp:
        work = Path(tmp)
        audio = work / "tone.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=880:duration=0.5",
                "-af",
                "adelay=500|500,apad",
                "-t",
                "1.5",
                str(audio),
            ],
            check=True,
        )
        episode = work / "episode.json"
        episode.write_text(
            json.dumps(
                {
                    "version": 1,
                    "id": work.name.replace("_", "-"),
                    "title": "Timing",
                    "language": "de",
                    "audio": str(audio.relative_to(ROOT)),
                    "durationMs": 1500,
                    "scenes": [
                        {
                            "id": "probe",
                            "type": "title",
                            "startMs": 0,
                            "endMs": 1500,
                            "heading": "Synchronisation",
                        }
                    ],
                    "captions": [{"text": "Testton", "startMs": 500, "endMs": 1000}],
                }
            )
        )
        manifest = prepare(episode)
        output = ROOT / "data/renders" / (work.name + ".mp4")
        output.parent.mkdir(parents=True, exist_ok=True)
        browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE")
        subprocess.run(
            [
                "node_modules/.bin/remotion",
                "render",
                "src/index.ts",
                "OwliPodcast",
                str(output),
                f"--props={manifest}",
                "--codec=h264",
                "--audio-codec=aac",
                "--concurrency=2",
                *([f"--browser-executable={browser}"] if browser else []),
            ],
            cwd=ROOT / "video",
            check=True,
        )
        streams = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(output)]
            )
        )["streams"]
        (video,) = [s for s in streams if s["codec_type"] == "video"]
        assert (video["codec_name"], video["width"], video["height"], video["r_frame_rate"]) == (
            "h264",
            1920,
            1080,
            "30/1",
        )
        assert any(s["codec_name"] == "aac" for s in streams)
        samples = array("h")
        samples.frombytes(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(output),
                    "-vn",
                    "-ar",
                    "8000",
                    "-ac",
                    "1",
                    "-f",
                    "s16le",
                    "-",
                ]
            )
        )
        active = [i / 8000 for i, v in enumerate(samples) if abs(v) > 500]
        assert active and abs(active[0] - 0.5) < 1 / 30 and abs(active[-1] - 1) < 1 / 30
        frames = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(output),
                "-an",
                "-vf",
                "crop=600:90:660:880,scale=120:18,format=gray",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        size = 120 * 18
        visible = [
            i for i in range(len(frames) // size) if max(frames[i * size : (i + 1) * size]) > 120
        ]
        assert visible == list(range(15, 30)), visible
        print("Audio and captions verified:", output)


if __name__ == "__main__":
    main()
