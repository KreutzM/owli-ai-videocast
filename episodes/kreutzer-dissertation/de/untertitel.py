"""Erstellt die separate deutsche SRT aus der freigegebenen Wortausrichtung."""

import hashlib
import json
import re
from pathlib import Path

from owli_pipeline.alignment import words_from_segments
from owli_pipeline.subtitles import write_srt

ROOT = Path("data")
OUTPUT = ROOT / "renders/kreutzer-dissertation/Millimeter-war-gestern-DE.srt"
ALIGNMENT = ROOT / "alignment/kreutzer-dissertation-de/kreutzer-dissertation.json"


def line_break(speech: str) -> str | None:
    if len(speech) <= 43:
        return speech
    parts = [
        (index, abs(2 * index - len(speech)))
        for index, letter in enumerate(speech)
        if letter == " " and index <= 43 and len(speech) - index - 1 <= 43
    ]
    if not parts:
        return None
    split, _ = min(parts, key=lambda candidate: candidate[1])
    return speech[:split] + "\n" + speech[split + 1 :]


def cues(words: list[dict], duration_ms: int) -> list[dict]:
    result: list[dict] = []
    for word in words:
        start, end = word["startMs"], word["endMs"]
        speech = word["text"]
        if start == 1087223:
            speech = "[Satzanfang unklar] " + speech
        last = result[-1] if result else None
        merged = last["text"] + " " + speech if last else ""
        if (
            last
            and start - last["endMs"] < 620
            and end - last["startMs"] <= 5800
            and len(merged) <= 78
            and line_break(merged) is not None
            and (not re.search(r"[.!?]$", last["text"]) or last["endMs"] - last["startMs"] < 1100)
            and start != 1087223
        ):
            last.update(endMs=end, text=merged)
        else:
            result.append({"startMs": start, "endMs": end, "text": speech})

    for index, cue in enumerate(result):
        boundary = result[index + 1]["startMs"] if index + 1 < len(result) else duration_ms
        if cue["endMs"] > boundary:
            raise ValueError("Überlappende Untertitel")
        reading_target = max(950, round(len(cue["text"]) * 1000 / 20))
        spoken_end = cue["endMs"]
        cue["endMs"] = min(boundary, spoken_end + 300, max(spoken_end, cue["startMs"] + reading_target))
        cue["text"] = line_break(cue["text"]) or cue["text"]
    return result


if __name__ == "__main__":
    episode = json.loads(
        Path("episodes/kreutzer-dissertation/de/episode.json").read_text(encoding="utf-8")
    )
    raw = ALIGNMENT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != episode["alignmentSha256"]:
        raise ValueError("Die Wortausrichtung weicht vom freigegebenen Transkript ab.")
    segments = json.loads(raw)["segments"]
    words = [
        word for s in segments for word in words_from_segments([s], [s], episode["durationMs"])
    ]
    captions = cues(words, episode["durationMs"])
    spoken = " ".join(
        caption["text"].replace("[Satzanfang unklar] ", "").replace("\n", " ")
        for caption in captions
    )
    if spoken != " ".join(word["text"] for word in words):
        raise ValueError(
            "Untertitelfassung und freigegebene Wortausrichtung weichen voneinander ab."
        )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    write_srt(captions, OUTPUT)
    print(f"{len(captions)} Untertitel · {OUTPUT}")
