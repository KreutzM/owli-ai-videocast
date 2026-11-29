"""Offline publishing packages; no network, credentials or upload."""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator

from .validation import ROOT, load_episode


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _frames(ms: int) -> int:
    return (ms * 30 + 999) // 1000


def _duration(episode: dict) -> float:
    branding = episode.get("branding", {})
    return sum(_frames(ms) for ms in (
        episode["durationMs"], branding.get("introMs", 0),
        branding.get("pauseBeforeOutroMs", 0), branding.get("outroMs", 0),
    )) / 30


def _clock(seconds: int) -> str:
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes:02}:{seconds:02}"


def chapters(episode: dict, metadata: dict) -> str:
    """Use editorially selected scene IDs, not every scene; include intro offset."""
    scenes = {s["id"]: s for s in episode["scenes"]}
    offset = _frames(episode.get("branding", {}).get("introMs", 0)) / 30
    rows = [(0, metadata["openingChapter"])]
    for scene_id in metadata["chapterSceneIds"]:
        if scene_id not in scenes:
            raise ValueError(f"Unknown chapter scene: {scene_id}")
        scene = scenes[scene_id]
        second = int(scene["startMs"] / 1000 + offset)
        rows.append((second, scene["heading"]))
    if len(rows) < 3 or any(b[0] - a[0] < 10 for a, b in zip(rows, rows[1:])):
        raise ValueError("Chapters need at least three entries, ordered and 10 seconds apart")
    if _duration(episode) - rows[-1][0] < 10:
        raise ValueError("Final chapter must be at least 10 seconds")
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
    chapters(episode, metadata)
    return metadata, episode, manifest


def _probe(video: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type", "-of", "json", str(video.resolve())],
        check=True, capture_output=True, text=True,
    )
    data = json.loads(result.stdout)
    if not {"video", "audio"} <= {s["codec_type"] for s in data["streams"]}:
        raise ValueError("MP4 must contain video and audio")
    return float(data["format"]["duration"])


_TIME = r"(\d{2}:\d{2}:\d{2},\d{3})"


def _seconds(timestamp: str) -> float:
    h, m, s = timestamp.replace(",", ".").split(":")
    if int(m) >= 60 or float(s) >= 60:
        raise ValueError("Invalid SRT timestamp")
    return int(h) * 3600 + int(m) * 60 + float(s)


def read_subtitles(path: Path, duration: float) -> list[tuple[str, str]]:
    """Check basic SRT structure and timing; human review of spoken content is required."""
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        raise ValueError("Subtitles are empty")
    result = []
    previous = 0.0
    for index, block in enumerate(re.split(r"\n\s*\n", raw), 1):
        lines = block.splitlines()
        match = re.fullmatch(_TIME + r" --> " + _TIME, lines[1] if len(lines) > 1 else "")
        if len(lines) < 3 or lines[0].strip() != str(index) or not match:
            raise ValueError(f"Invalid SRT cue {index}")
        start, end = map(_seconds, match.groups())
        if not previous <= start < end <= duration + 0.05:
            raise ValueError(f"Overlapping or out-of-range SRT cue {index}")
        previous = end
        result.append((match[1], "\n".join(lines[2:])))
    return result


def prepare_publication(
    metadata_path: Path, video: Path, subtitles: Path, thumbnail: Path, output: Path,
) -> Path:
    metadata, episode, manifest = load_publication(metadata_path)
    for path, suffixes in ((video, {".mp4"}), (subtitles, {".srt"}),
                           (thumbnail, {".png", ".jpg", ".jpeg"})):
        if not path.is_file() or path.suffix.lower() not in suffixes or not path.stat().st_size:
            raise ValueError(f"Missing or unsupported input: {path}")
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; choose a new directory")
    duration = _probe(video)
    if abs(duration - _duration(episode)) > 0.15:
        raise ValueError("MP4 duration does not match selected episode/variant")
    cues = read_subtitles(subtitles, duration)
    chapter_text = chapters(episode, metadata)
    description = "\n\n".join([metadata["description"], chapter_text,
                               " ".join(metadata["hashtags"])]).strip() + "\n"
    if len(description) > 5000:
        raise ValueError("YouTube description exceeds 5000 characters")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".publishing-", dir=output.parent) as temp:
        stage = Path(temp) / "package"
        stage.mkdir()
        shutil.copy2(video, stage / "video.mp4")
        shutil.copy2(subtitles, stage / "subtitles.srt")
        shutil.copy2(thumbnail, stage / ("thumbnail" + thumbnail.suffix.lower()))
        (stage / "description.txt").write_text(description, encoding="utf-8")
        (stage / "chapters.txt").write_text(chapter_text + "\n", encoding="utf-8")
        label = "Untertiteltranskript" if metadata["language"] == "de" else "Caption transcript"
        paragraphs = "\n".join(
            f"<p><time>{html.escape(start)}</time> {html.escape(text)}</p>"
            for start, text in cues
        )
        (stage / "transcript.html").write_text(
            f'<!doctype html><html lang="{metadata["language"]}"><meta charset="utf-8">'
            f"<title>{html.escape(label)} – {html.escape(metadata['title'])}</title>"
            f"<h1>{html.escape(label)}</h1><main>{paragraphs}</main></html>\n",
            encoding="utf-8",
        )
        _write_json(stage / "youtube.json", {
            **metadata, "description": description, "privacyStatus": "private",
            "publicationStatus": "draft", "manifestSha256": _digest(manifest),
            "metadataSha256": _digest(metadata_path),
        })
        checklist = (
            "# Freigabe / Release review\n\n"
            "- [ ] Gewählte MP4-Fassung und SRT am Player prüfen / Verify selected media\n"
            "- [ ] Auch Förder-Narration untertitelt / Caption funding narration\n"
            "- [ ] Fachliche Richtigkeit, Bildrechte, Logos, KI-Kennzeichnung prüfen\n"
            "- [ ] Ohne Bild verständlich; visuelle Zusatzinformationen beschreiben\n"
            "- [ ] Thumbnail, Kapitel, Sprachversionen und Links kontrollieren\n"
            "- [ ] Förderzuordnung schriftlich klären / Confirm funding attribution\n"
            "- [ ] Redaktionelle Freigabe dokumentieren / Record editorial approval\n\n"
            f"Funding review: {metadata['fundingReview']}\n"
            "No publication or approval is implied by this package.\n"
        )
        (stage / "release-checklist.md").write_text(checklist, encoding="utf-8")
        hashes = "".join(f"{_digest(p)}  {p.name}\n" for p in sorted(stage.iterdir()))
        (stage / "checksums.sha256").write_text(hashes, encoding="utf-8")
        if output.exists():
            raise ValueError("Output already exists")
        stage.rename(output)
    return output
