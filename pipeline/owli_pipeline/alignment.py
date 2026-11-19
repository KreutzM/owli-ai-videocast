"""Correct timed WhisperX segments and convert aligned words to reviewed caption candidates."""

import json
import math
import subprocess
from pathlib import Path


def audio_duration(path: Path) -> int:
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=index,duration:format=duration",
            "-of",
            "json",
            str(path.resolve()),
        ]
    )
    info = json.loads(probe)
    if not info["streams"]:
        raise ValueError("No audio stream")
    seconds = info["streams"][0].get("duration") or info["format"].get("duration")
    if seconds in (None, "N/A"):
        raise ValueError("Cannot determine audio duration")
    return round(1000 * float(seconds))


def words_from_segments(source: list, aligned: list, duration: int) -> list[dict]:
    words = []
    previous = 0
    entries = [word for segment in aligned for word in segment.get("words", [])]
    expected = "".join("".join(segment["text"].split()) for segment in source)
    if expected != "".join(w["word"].strip() for w in entries):
        raise ValueError("Alignment lost corrected text. Review segment boundaries.")
    for word in entries:
        if "start" not in word or "end" not in word:
            raise ValueError("Unaligned word. Review the corrected segment.")
        start, end = (round(word[k] * 1000) for k in ("start", "end"))
        if not previous <= start < end <= duration:
            raise ValueError("Invalid word timing. Review segment boundaries.")
        words.append({"text": word["word"].strip(), "startMs": start, "endMs": end})
        previous = end
    return words


def group_captions(words: list) -> list[dict]:
    cues = []
    for word in words:
        start, end, text = word["startMs"], word["endMs"], word["text"]
        if not (
            type(start) is int
            and type(end) is int
            and 0 <= start < end
            and isinstance(text, str)
            and text.strip()
        ):
            raise ValueError("Invalid word")
        last = cues[-1] if cues else None
        if last and start < last["endMs"]:
            raise ValueError("Overlapping words")
        if (
            last
            and start - last["endMs"] < 650
            and end - last["startMs"] <= 5000
            and len(last["text"]) + len(text) < 72
        ):
            last.update(endMs=end, text=last["text"] + " " + text)
        else:
            cues.append({"startMs": start, "endMs": end, "text": text})
    if not cues:
        raise ValueError("No aligned words")
    return cues


def align(audio: Path, corrected: Path, language: str, python: Path) -> Path:
    segments = json.loads(corrected.read_text())["segments"]
    duration = audio_duration(audio)
    previous = 0
    for segment in segments:
        start, end = segment["start"], segment["end"]
        if not (
            math.isfinite(end)
            and previous <= start < end <= duration / 1000 + 0.0005
            and segment["text"].strip()
        ):
            raise ValueError("Invalid corrected segment")
        previous = end
    if not segments:
        raise ValueError("No corrected segments")
    # Run the optional model in its own interpreter, keeping torch outside the main CLI.
    worker = Path(__file__).with_name("whisper_worker.py")
    result = subprocess.run(
        [python, worker, audio, language],
        input=json.dumps(segments),
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    words = words_from_segments(segments, json.loads(result.stdout), duration)
    target = corrected.with_name(corrected.stem + ".words.json")
    target.write_text(json.dumps(words, ensure_ascii=False, indent=2) + "\n")
    return target
