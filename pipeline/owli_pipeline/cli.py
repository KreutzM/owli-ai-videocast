"""CLI for validation, staging media and subtitles."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .alignment import align, audio_duration, group_captions, words_from_segments
from .preview import DEFAULT_VAAPI_DEVICE, transcode_preview
from .publishing import prepare_publication
from .subtitles import write_srt
from .validation import ROOT, load_episode, resolve_asset


def prepare(path: Path) -> Path:
    """Stage assets for Remotion without mutating the tracked storyboard."""
    data = load_episode(path)
    episode_slug = data["id"] + "-" + data["language"]
    staged = json.loads(json.dumps(data))
    variant = staged.pop("variant", None)
    slug = f"{episode_slug}.{variant}" if variant else episode_slug
    public = ROOT / "video" / "public" / "generated" / slug
    public.mkdir(parents=True, exist_ok=True)

    if "alignmentSha256" in staged:
        alignment = ROOT / "data/alignment" / episode_slug / (data["id"] + ".json")
        raw = alignment.read_bytes()
        if hashlib.sha256(raw).hexdigest() != staged.pop("alignmentSha256"):
            raise ValueError("Alignment differs from reviewed transcript: " + str(alignment))
        segments = json.loads(raw)["segments"]
        captions = []
        for segment in segments:
            words = words_from_segments([segment], [segment], data["durationMs"])
            if captions and words and words[0]["startMs"] < captions[-1]["endMs"]:
                raise ValueError("Overlapping caption segments in reviewed alignment")
            captions.extend(group_captions(words))
        if not captions:
            raise ValueError("Reviewed alignment contains no captions")
        staged["captions"] = captions

    if data.get("audio"):
        src = resolve_asset(data["audio"])
        measured = audio_duration(src)
        if abs(measured - data["durationMs"]) > 33:
            raise ValueError(f"Audio duration {measured} ms differs from manifest by over one frame")
        dst = public / ("audio" + src.suffix.lower())
        shutil.copy2(src, dst)
        staged["audio"] = "generated/" + slug + "/" + dst.name

    branding = staged.get("branding")
    if branding:
        for key in ("intro", "outro", "narration"):
            if key not in branding:
                continue
            src = resolve_asset(branding[key])
            if key == "narration" and audio_duration(src) > branding["outroMs"]:
                raise ValueError("Branding narration exceeds outro duration")
            dst = public / ("branding-" + key + src.suffix.lower())
            shutil.copy2(src, dst)
            branding[key] = "generated/" + slug + "/" + dst.name

    for scene in staged["scenes"]:
        if scene["type"] in {"image", "diagram", "model"} and scene.get("asset"):
            src = resolve_asset(scene["asset"])
            dst = public / (scene["id"] + src.suffix.lower())
            shutil.copy2(src, dst)
            scene["asset"] = "generated/" + slug + "/" + dst.name

    manifest = ROOT / "data" / "manifests" / (slug + ".json")
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(staged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    captions = staged.get("captions", [])
    if branding:
        # Remotion starts the episode on the first full frame after the intro.
        offset = round(((branding["introMs"] * 30 + 999) // 1000) * 1000 / 30)
        captions = [
            {**c, "startMs": c["startMs"] + offset, "endMs": c["endMs"] + offset}
            for c in captions
        ]
    write_srt(captions, ROOT / "data" / "captions" / (slug + ".srt"))
    return manifest


def transcribe(audio: Path, language: str, model: str) -> Path:
    """Call a separately installed WhisperX binary in CPU/INT8 mode."""
    if not audio.is_file():
        raise FileNotFoundError(audio)
    if len(language) != 2 or not language.isascii() or not language.isalpha() or not language.islower():
        raise ValueError("Use a two-letter lowercase language code")
    target = ROOT / "data" / "alignment" / (audio.stem + "-" + language)
    target.mkdir(parents=True, exist_ok=True)
    cmd = [
        "whisperx", str(audio.resolve()), "--language", language, "--model", model,
        "--device", "cpu", "--compute_type", "int8",
        "--output_format", "json", "--output_dir", str(target),
        "--batch_size", "2",
    ]
    subprocess.run(cmd, check=True)
    return target / (audio.stem + ".json")


def main() -> None:
    parser = argparse.ArgumentParser(prog="owli", description="Owli-AI Videocast tools")
    commands = parser.add_subparsers(dest="command", required=True)
    validate_cmd = commands.add_parser("validate", help="Validate an episode JSON")
    validate_cmd.add_argument("episode", type=Path)
    prepare_cmd = commands.add_parser("prepare", help="Stage media, captions and render props")
    prepare_cmd.add_argument("episode", type=Path)
    transcribe_cmd = commands.add_parser("transcribe", help="Run optional WhisperX on CPU")
    transcribe_cmd.add_argument("audio", type=Path)
    transcribe_cmd.add_argument("--language", default="de")
    transcribe_cmd.add_argument("--model", default="small")
    align_cmd = commands.add_parser("align", help="Align corrected WhisperX JSON segments")
    align_cmd.add_argument("audio", type=Path)
    align_cmd.add_argument("corrected", type=Path)
    align_cmd.add_argument("--language", required=True)
    align_cmd.add_argument("--python", type=Path, default=ROOT / ".venv-whisperx/bin/python")
    cues_cmd = commands.add_parser("captions", help="Write caption candidates and SRT beside words")
    cues_cmd.add_argument("words", type=Path)
    probe_cmd = commands.add_parser("duration", help="Print audio duration in milliseconds")
    probe_cmd.add_argument("audio", type=Path)
    publish_cmd = commands.add_parser("publish-prepare", help="Build a local YouTube review package")
    publish_cmd.add_argument("metadata", type=Path)
    publish_cmd.add_argument("--video", type=Path)
    publish_cmd.add_argument("--subtitles", type=Path)
    publish_cmd.add_argument("--thumbnail", type=Path)
    publish_cmd.add_argument("--output", type=Path, required=True)
    preview_cmd = commands.add_parser("preview-vaapi", help="Transcode a local H.264 preview on the GPU")
    preview_cmd.add_argument("video", type=Path)
    preview_cmd.add_argument("--output", type=Path, required=True)
    preview_cmd.add_argument("--device", type=Path, default=DEFAULT_VAAPI_DEVICE)
    preview_cmd.add_argument("--bitrate-kbps", type=int, default=3000)
    arguments = parser.parse_args()

    try:
        if arguments.command == "publish-prepare":
            print(prepare_publication(arguments.metadata, arguments.video, arguments.subtitles,
                                      arguments.thumbnail, arguments.output))
        elif arguments.command == "preview-vaapi":
            print(transcode_preview(arguments.video, arguments.output, device=arguments.device,
                                    bitrate_kbps=arguments.bitrate_kbps))
        elif arguments.command == "duration":
            print(audio_duration(arguments.audio))
        elif arguments.command == "align":
            print(align(arguments.audio, arguments.corrected, arguments.language, arguments.python))
        elif arguments.command == "captions":
            cues = group_captions(json.loads(arguments.words.read_text()))
            output = arguments.words.with_suffix(".captions.json")
            output.write_text(json.dumps(cues, ensure_ascii=False, indent=2) + "\n")
            write_srt(cues, output.with_suffix(".srt"))
            print(output)
        elif arguments.command == "validate":
            episode = load_episode(arguments.episode)
            print("Valid:", episode["id"], episode["language"])
        elif arguments.command == "prepare":
            print("Render props:", prepare(arguments.episode))
        elif arguments.command == "transcribe":
            print("WhisperX JSON:", transcribe(arguments.audio, arguments.language, arguments.model))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print("Error:", exc, file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
