"""Frame a finished H.264 episode without rendering or encoding its pictures again."""

from __future__ import annotations

import json
import subprocess
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from .publishing import FPS


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *args], check=True)


def video_stream(path: Path) -> dict:
    entries = ("codec_name,profile,pix_fmt,level,color_range,width,height,r_frame_rate,"
               "avg_frame_rate,time_base,nb_frames,duration_ts")
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        f"stream={entries}", "-of", "json", str(path),
    ])
    stream, = json.loads(data)["streams"]
    return {key: value for key, value in stream.items() if key != "side_data_list"}


def encode_card(still: Path, target: Path, frames: int) -> None:
    """Encode a static RGB card in the same format as the existing Owli review exports."""
    ffmpeg("-threads", "1", "-filter_threads", "1", "-loop", "1", "-framerate", str(FPS),
           "-i", str(still), "-frames:v", str(frames), "-c:v", "libx264", "-threads:v", "1",
           "-preset", "fast", "-pix_fmt", "yuvj420p", "-color_range", "pc",
           "-video_track_timescale", "90000", str(target))


def join_branding(
    target: Path, videos: list[tuple[Path, int]], master: Path, *,
    intro_ms: int, outro_ms: int, narration: Path | None, total_ms: int,
) -> None:
    """Copy the four verified picture streams and encode one continuous AAC track."""
    streams = []
    for path, frames in videos:
        stream = video_stream(path)
        if (stream["codec_name"] != "h264" or int(stream.pop("nb_frames")) != frames
                or Fraction(stream.pop("duration_ts")) * Fraction(stream["time_base"]) != Fraction(frames, FPS)):
            raise ValueError(f"Unexpected video frame count or duration: {path}")
        if any(Fraction(stream[key]) != FPS for key in ("avg_frame_rate", "r_frame_rate")):
            raise ValueError(f"Expected {FPS} fps: {path}")
        streams.append(stream)
    if any(stream != streams[0] for stream in streams):
        raise ValueError(f"Incompatible video streams: {streams}")

    with TemporaryDirectory(prefix="owli-ffconcat-") as directory:
        concat = Path(directory) / "segments.ffconcat"
        # Files are named with fixed identifiers in a private directory. The explicit frame durations
        # prevent an audio or container duration from setting the offsets of subsequent video segments.
        lines = ["ffconcat version 1.0"]
        for index, (path, frames) in enumerate(videos):
            link = concat.with_name(f"{index}.mp4")
            link.symlink_to(path.resolve())
            lines.extend((f"file {link.name}", f"duration {frames / FPS:.9f}"))
        concat.write_text("\n".join(lines) + "\n", encoding="utf-8")
        _mux_branding_audio(target, ["-f", "concat", "-safe", "1", "-i", str(concat)], master,
                            intro_ms=intro_ms, outro_ms=outro_ms, narration=narration, total_ms=total_ms)


def remux_branding_audio(
    target: Path, picture: Path, master: Path, *,
    intro_ms: int, outro_ms: int, narration: Path, total_ms: int, outro_gain_db: float,
) -> None:
    """Copy the whole existing video track and rebuild audio from the original masters."""
    _mux_branding_audio(target, ["-i", str(picture)], master, intro_ms=intro_ms,
                        outro_ms=outro_ms, narration=narration, total_ms=total_ms, outro_gain_db=outro_gain_db)


def _mux_branding_audio(
    target: Path, picture_input: list[str], master: Path, *,
    intro_ms: int, outro_ms: int, narration: Path | None, total_ms: int, outro_gain_db: float = 0,
) -> None:
    delay = f"[1:a]adelay={intro_ms}:all=1"
    tail = f"apad,atrim=duration={total_ms}ms[a]"
    audio_inputs = ["-i", str(master)]
    graph = f"{delay},{tail}"
    if narration is not None:
        gain = f",volume={outro_gain_db:g}dB" if outro_gain_db else ""
        audio_inputs.extend(("-i", str(narration)))
        graph = (
            f"{delay}[main];"
            f"[2:a]aresample=24000{gain},adelay={outro_ms}:all=1[fund];"
            f"[main][fund]amix=inputs=2:duration=longest:normalize=0,{tail}"
        )
    ffmpeg("-filter_complex_threads", "1", *picture_input, *audio_inputs, "-filter_complex", graph,
           "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", str(target))
