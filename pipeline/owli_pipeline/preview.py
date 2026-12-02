"""Create a separate H.264 preview with FFmpeg's VA-API encoder."""

from __future__ import annotations

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

DEFAULT_VAAPI_DEVICE = Path("/dev/dri/renderD128")


def transcode_preview(source: Path, output: Path, *, device: Path, bitrate_kbps: int) -> Path:
    """Encode the first video stream, copying the first audio stream if present."""
    if not source.is_file():
        raise FileNotFoundError(source)
    if output.suffix.lower() != ".mp4":
        raise ValueError("Preview output must have an .mp4 extension")
    if bitrate_kbps <= 0:
        raise ValueError("Preview bitrate must be positive")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    bitrate = f"{bitrate_kbps}k"
    with TemporaryDirectory(prefix=".preview-", dir=output.parent) as directory:
        staged = Path(directory) / "preview.mp4"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-n",
                "-init_hw_device", f"vaapi=preview:{device}", "-filter_hw_device", "preview",
                "-threads", "2", "-i", str(source.resolve()), "-map", "0:V:0",
                "-map", "0:a:0?", "-filter_threads", "1", "-vf", "format=nv12,hwupload",
                "-c:v", "h264_vaapi", "-profile:v", "high", "-rc_mode", "CBR",
                "-b:v", bitrate, "-maxrate:v", bitrate, "-bufsize:v", f"{2 * bitrate_kbps}k",
                "-g", "60", "-bf", "0", "-c:a", "copy", "-movflags", "+faststart",
                str(staged),
            ],
            check=True,
        )
        output.hardlink_to(staged)
    return output
