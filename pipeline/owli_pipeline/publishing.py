"""Validate and build local publishing review packages."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import tempfile
from itertools import pairwise
from math import isfinite
from pathlib import Path

from jsonschema import Draft202012Validator

from .alignment import audio_duration
from .subtitles import _srt_time, write_srt
from .thumbnail import render_thumbnail
from .validation import ROOT, load_episode, resolve_asset

FPS = 30
SUBTITLE_TOLERANCE_MS = 50
_TIME = r"([0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3})"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _frames(ms: int) -> int:
    return (ms * FPS + 999) // 1000


def _timing(episode: dict) -> tuple[int, int, int, int]:
    """Frame boundaries of the podcast and outro, and total frame count."""
    branding = episode.get("branding", {})
    intro = _frames(branding.get("introMs", 0))
    body_end = intro + _frames(episode["durationMs"])
    outro = body_end + _frames(branding.get("pauseBeforeOutroMs", 0))
    return intro, body_end, outro, outro + _frames(branding.get("outroMs", 0))


def _duration(episode: dict) -> float:
    return _timing(episode)[-1] / FPS


def _clock(seconds: int) -> str:
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours}:{minutes:02}:{seconds:02}" if hours else f"{minutes:02}:{seconds:02}"


def chapters(episode: dict, metadata: dict) -> str:
    """Use editorial scene starts on the same frame clock as Remotion."""
    scenes = {scene["id"]: scene for scene in episode["scenes"]}
    intro, body_end, outro, total = _timing(episode)
    rows = [(0, metadata["openingChapter"])]
    for scene_id in metadata["chapterSceneIds"]:
        if scene_id not in scenes:
            raise ValueError(f"Unknown chapter scene: {scene_id}")
        scene = scenes[scene_id]
        frame = intro + _frames(scene["startMs"])
        if frame >= body_end:
            raise ValueError(f"Chapter begins outside the podcast: {scene_id}")
        rows.append((frame // FPS, scene["heading"]))
    if "outroChapter" in metadata:
        if outro == total:
            raise ValueError("An outro chapter requires an outro")
        rows.append((outro // FPS, metadata["outroChapter"]))
    if len(rows) < 3 or any(b[0] - a[0] < 10 for a, b in pairwise(rows)):
        raise ValueError("Chapters need at least three entries, ordered and 10 seconds apart")
    if total / FPS - rows[-1][0] < 10:
        raise ValueError("Final chapter must be at least 10 seconds")
    if any(not label.strip() or len(label.splitlines()) != 1 for _, label in rows):
        raise ValueError("Chapter headings must fit on one line")
    return "\n".join(f"{_clock(second)} {label}" for second, label in rows)


def load_publication(path: Path) -> tuple[dict, dict, Path]:
    metadata = _json(path)
    schema = _json(ROOT / "schemas/publishing.schema.json")
    errors = list(Draft202012Validator(schema).iter_errors(metadata))
    if errors:
        raise ValueError("Invalid publishing metadata: " + "; ".join(e.message for e in errors))
    manifest = (path.parent / metadata["manifest"]).resolve()
    if not manifest.is_relative_to((ROOT / "episodes").resolve()):
        raise ValueError("Manifest must be inside episodes/")
    episode = load_episode(manifest)
    for key in ("id", "language", "variant"):
        if metadata.get(key) != episode.get(key):
            raise ValueError(f"Publication and manifest disagree: {key}")
    if episode.get("burnCaptions", True):
        raise ValueError("The selected manifest must set burnCaptions to false")
    if metadata.get("fundingCaptions") and not episode.get("branding", {}).get("narration"):
        raise ValueError("Funding captions require an outro narration")
    chapters(episode, metadata)
    return metadata, episode, manifest


def _ffprobe(path: Path, entries: str) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", str(path.resolve())],
        check=False, capture_output=True, text=True,
    )
    if result.returncode:
        raise ValueError(f"Cannot probe {path.name}: {result.stderr.strip()}")
    return json.loads(result.stdout)


def _probe(video: Path, language: str) -> float:
    data = _ffprobe(
        video,
        "format=format_name,duration:stream=codec_type,codec_name,width,height,avg_frame_rate,"
        "start_time,duration,closed_captions:stream_tags=language",
    )
    streams = {stream["codec_type"]: stream for stream in data["streams"]}
    if len(data["streams"]) != 2 or streams.keys() != {"video", "audio"}:
        raise ValueError("MP4 must contain exactly one video and one audio stream")
    picture, audio = streams["video"], streams["audio"]
    if "mp4" not in data["format"]["format_name"].split(","):
        raise ValueError("Expected an MP4 container")
    if (picture["codec_name"], picture["width"], picture["height"], picture["avg_frame_rate"]) != (
        "h264", 1920, 1080, f"{FPS}/1"
    ) or audio["codec_name"] != "aac":
        raise ValueError("MP4 must use 1920 × 1080 H.264 at 30 fps and AAC audio")
    if picture.get("closed_captions", 0):
        raise ValueError("MP4 contains closed captions")
    audio_language = audio.get("tags", {}).get("language", "und")
    expected = {"de": {"deu", "ger"}, "en": {"eng"}}[language]
    if audio_language not in expected | {"und"}:
        raise ValueError("MP4 audio language differs from publishing metadata")
    duration = float(data["format"]["duration"])
    for stream in (picture, audio):
        start = float(stream["start_time"])
        stream_end = start + float(stream["duration"])
        if not (
            isfinite(duration) and abs(start) <= 1 / FPS and abs(stream_end - duration) <= 0.15
        ):
            raise ValueError("MP4 tracks disagree on start or end time")
    return duration


def _check_thumbnail(path: Path) -> None:
    data = _ffprobe(path, "stream=codec_name,width,height")
    if len(data["streams"]) != 1:
        raise ValueError("Thumbnail must be a single PNG or JPEG image")
    image = data["streams"][0]
    codec = "png" if path.suffix.lower() == ".png" else "mjpeg"
    width, height = image["width"], image["height"]
    if image["codec_name"] != codec or width < 640 or width * 9 != height * 16:
        raise ValueError("Thumbnail must be a 16:9 PNG or JPEG, at least 640 pixels wide")
    # Decode the complete frame in addition to probing headers.
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path.resolve()), "-f", "null", "-"],
        check=True, capture_output=True,
    )


def _milliseconds(timestamp: str) -> int:
    hours, minutes, seconds, millis = map(int, re.split("[:,]", timestamp))
    if minutes >= 60 or seconds >= 60:
        raise ValueError("Invalid SRT timestamp")
    return (hours * 3600 + minutes * 60 + seconds) * 1000 + millis


def read_subtitles(path: Path, duration: float) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        raise ValueError("Subtitles are empty")
    result = []
    for index, block in enumerate(re.split(r"\n[^\S\n]*\n", raw), 1):
        lines = block.splitlines()
        match = re.fullmatch(_TIME + r" --> " + _TIME, lines[1] if len(lines) > 1 else "")
        if len(lines) < 3 or lines[0].strip() != str(index) or not match:
            raise ValueError(f"Invalid SRT cue {index}")
        text = "\n".join(lines[2:]).strip()
        if not text or any(ord(char) < 32 and char not in "\n\t" for char in text):
            raise ValueError(f"Invalid text in SRT cue {index}")
        start, end = map(_milliseconds, match.groups())
        result.append({"startMs": start, "endMs": end, "text": text})
    _check_cues(result, round(duration * 1000))
    return result


def _check_cues(cues: list[dict], duration_ms: int) -> None:
    previous = 0
    for index, cue in enumerate(cues, 1):
        start, end = cue["startMs"], cue["endMs"]
        if not previous <= start < end <= duration_ms + SUBTITLE_TOLERANCE_MS:
            raise ValueError(f"Overlapping or out-of-range SRT cue {index}")
        previous = end


def _release_cues(
    cues: list[dict], metadata: dict, episode: dict, duration: float, narration_ms: int,
) -> list[dict]:
    intro, body_end, outro, _ = (round(frame * 1000 / FPS) for frame in _timing(episode))
    extra = [
        {**cue, "startMs": cue["startMs"] + outro, "endMs": cue["endMs"] + outro}
        for cue in metadata.get("fundingCaptions", [])
    ]
    cues = [*cues, *extra]
    _check_cues(cues, round(duration * 1000))
    body = [cue for cue in cues if cue["startMs"] < outro]
    funding = cues[len(body):]
    if not body or body[0]["startMs"] < intro - SUBTITLE_TOLERANCE_MS:
        raise ValueError("SRT starts before the podcast")
    if body[-1]["endMs"] > body_end + SUBTITLE_TOLERANCE_MS:
        raise ValueError("A podcast cue runs into the outro or its pause")
    if narration_ms and (
        not funding or funding[0]["startMs"] > outro + 2500
        or funding[-1]["endMs"] < outro + narration_ms - 2500
        or funding[-1]["endMs"] > outro + narration_ms + 250
    ):
        raise ValueError("SRT does not cover the start and end of the funding narration")
    if funding and not narration_ms:
        raise ValueError("SRT has outro cues without an outro narration")
    return _readable_cues(body) + _readable_cues(funding)


def _readable_cues(cues: list[dict]) -> list[dict]:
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


def _input(
    metadata: dict, key: str, path: Path | None, suffixes: set[str],
) -> tuple[Path, str]:
    assignment = metadata.get("media", {}).get(key)
    if path is None and assignment:
        path = ROOT / assignment["path"]
        if not path.resolve().is_relative_to((ROOT / "data").resolve()):
            raise ValueError(f"Assigned {key} must be inside data/")
    if path is None or not path.is_file() or path.suffix.lower() not in suffixes:
        raise ValueError(f"Missing or unsupported {key}: {path or 'specify --' + key}")
    digest = _digest(path)
    if assignment and digest != assignment["sha256"]:
        raise ValueError(f"SHA-256 mismatch for assigned {key}: {path}")
    return path, digest


def _transcript(metadata: dict, cues: list[dict]) -> str:
    language = metadata["language"]
    label = "Untertiteltranskript" if language == "de" else "Caption transcript"
    title = html.escape(metadata["title"])
    paragraphs = "\n".join(
        f'<p><a href="video.mp4#t={cue["startMs"] / 1000:.3f}">'
        f'{_srt_time(cue["startMs"])}</a> {html.escape(cue["text"])}</p>'
        for cue in cues
    )
    return (
        f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{label} – {title}</title><style>"
        "body{max-width:75ch;margin:2rem auto;padding:0 1rem;font:1.125rem/1.6 system-ui}"
        f"</style></head><body><main><h1>{title}</h1><h2>{label}</h2>{paragraphs}"
        "</main></body></html>\n"
    )


def prepare_publication(
    metadata_path: Path, video: Path | None, subtitles: Path | None,
    thumbnail: Path | None, output: Path,
) -> Path:
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; choose a new directory")
    metadata, episode, manifest = load_publication(metadata_path)
    video, video_hash = _input(metadata, "video", video, {".mp4"})
    subtitles, srt_hash = _input(metadata, "subtitles", subtitles, {".srt"})
    duration = _probe(video, metadata["language"])
    if abs(duration - _duration(episode)) > 0.15:
        raise ValueError("MP4 duration does not match selected episode/variant")
    narration = episode.get("branding", {}).get("narration")
    narration_ms = audio_duration(resolve_asset(narration)) if narration else 0
    cues = _release_cues(read_subtitles(subtitles, duration), metadata, episode, duration, narration_ms)
    chapter_text = chapters(episode, metadata)
    description = "\n\n".join(
        filter(None, [metadata["description"], chapter_text, " ".join(metadata["hashtags"])])
    ).strip() + "\n"
    if len(description.encode("utf-8")) > 5000:
        raise ValueError("YouTube description exceeds 5000 UTF-8 bytes")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".publishing-", dir=output.parent) as temp:
        stage = Path(temp) / "package"
        stage.mkdir()
        if thumbnail is None:
            staged_thumb = stage / "thumbnail.jpg"
            render_thumbnail(metadata, stage.parent / staged_thumb.name)
            shutil.move(stage.parent / staged_thumb.name, staged_thumb)
        else:
            thumbnail, _ = _input(metadata, "thumbnail", thumbnail, {".png", ".jpg", ".jpeg"})
            staged_thumb = stage / ("thumbnail" + thumbnail.suffix.lower())
            shutil.copy2(thumbnail, staged_thumb)
        _check_thumbnail(staged_thumb)
        shutil.copy2(video, stage / "video.mp4")
        if _digest(stage / "video.mp4") != video_hash or _digest(subtitles) != srt_hash:
            raise ValueError("Source media changed during packaging")
        write_srt(cues, stage / "subtitles.srt")
        (stage / "description.txt").write_text(description, encoding="utf-8")
        (stage / "chapters.txt").write_text(chapter_text + "\n", encoding="utf-8")
        (stage / "transcript.html").write_text(_transcript(metadata, cues), encoding="utf-8")
        _write_json(stage / "youtube.json", {
            **metadata, "description": description, "privacyStatus": "private",
            "publicationStatus": "draft", "manifestSha256": _digest(manifest),
            "metadataSha256": _digest(metadata_path), "videoSha256": video_hash,
            "sourceSubtitlesSha256": srt_hash, "durationSeconds": duration,
            "thumbnailFile": staged_thumb.name, "captionCount": len(cues),
        })
        checklist = (
            "# Freigabe / Release review\n\n"
            "- [ ] MP4, Kapitel und separate SRT im Player prüfen / Check video, chapters and captions\n"
            "- [ ] Fachlichkeit, visuelle Zusatzinformationen und Bildrechte prüfen / "
            "Check accuracy, visual information and rights\n"
            "- [ ] KI-Kennzeichnung prüfen / Review AI disclosure\n"
            "- [ ] Förderzuordnung und Partnernamen freigeben / Approve funding and partner credits\n"
            "- [ ] Redaktionelle Freigabe dokumentieren / Record editorial approval\n\n"
            f"{metadata['fundingReview']}\n"
        )
        (stage / "release-checklist.md").write_text(checklist, encoding="utf-8")
        hashes = "".join(f"{_digest(p)}  {p.name}\n" for p in sorted(stage.iterdir()))
        # mkdir is exclusive even if another process creates an empty output directory.
        output.mkdir()
        try:
            for path in sorted(stage.iterdir()):
                path.rename(output / path.name)
            (output / "checksums.sha256").write_text(hashes, encoding="utf-8")
        except BaseException:
            shutil.rmtree(output)
            raise
    return output
