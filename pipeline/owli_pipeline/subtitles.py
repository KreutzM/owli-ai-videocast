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
