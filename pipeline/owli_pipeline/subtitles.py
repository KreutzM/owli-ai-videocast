"""Formatting shared by podcast and release subtitles."""

from pathlib import Path


def _srt_time(milliseconds: int) -> str:
    hours, rest = divmod(milliseconds, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, ms = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def write_srt(captions: list[dict], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(
        f"{number}\n{_srt_time(item['startMs'])} --> {_srt_time(item['endMs'])}\n"
        f"{item['text'].strip()}\n\n"
        for number, item in enumerate(captions, 1)
    )
    output.write_text(content, encoding="utf-8")


def readable_cues(cues: list[dict]) -> list[dict]:
    """Join fleeting adjacent cues and wrap long lines without changing spoken words."""
    result = []
    for cue in cues:
        if result:
            prev = result[-1]
            joined = " ".join((prev["text"] + " " + cue["text"]).split())
            if (
                min(prev["endMs"] - prev["startMs"], cue["endMs"] - cue["startMs"]) < 500
                and cue["startMs"] - prev["endMs"] <= 550
                and cue["endMs"] - prev["startMs"] <= 7000
                and len(joined) <= 86
            ):
                result[-1] = {**prev, "endMs": cue["endMs"], "text": joined}
                continue
        result.append(dict(cue))
    for cue in result:
        lines = cue["text"].splitlines()
        if len(lines) <= 2 and max(map(len, lines)) <= 42:
            continue
        words = cue["text"].split()
        if len(words) > 1:
            pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
            cue["text"] = "\n".join(min(pairs, key=lambda pair: max(map(len, pair))))
    return result
