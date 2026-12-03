import subprocess
from pathlib import Path

import pytest
from owli_pipeline import preview


def test_vaapi_preview_publishes_separately(tmp_path, monkeypatch):
    source = tmp_path / "master.mp4"
    source.write_bytes(b"master")
    output = tmp_path / "review" / "preview.mp4"
    device = Path("/dev/dri/renderD129")

    def encode(command, *, check):
        assert check
        assert command[command.index("-init_hw_device") + 1] == f"vaapi=preview:{device}"
        assert command[command.index("-c:v") + 1] == "h264_vaapi"
        assert command[command.index("-c:a") + 1] == "copy"
        assert command[command.index("-b:v") + 1] == "2500k"
        assert not output.exists()
        Path(command[-1]).write_bytes(b"preview")

    monkeypatch.setattr(preview.subprocess, "run", encode)
    assert preview.transcode_preview(source, output, device=device, bitrate_kbps=2500) == output
    assert output.read_bytes() == b"preview"
    assert source.read_bytes() == b"master"
    with pytest.raises(FileExistsError):
        preview.transcode_preview(source, output, device=device, bitrate_kbps=2500)
    assert list(output.parent.iterdir()) == [output]


@pytest.mark.parametrize("concurrent_output", [False, True])
def test_vaapi_preview_failure_preserves_output_directory(tmp_path, monkeypatch, concurrent_output):
    source = tmp_path / "master.mp4"
    source.write_bytes(b"master")
    output = tmp_path / "preview.mp4"

    def encode(command, *, check):
        assert check
        Path(command[-1]).write_bytes(b"partial")
        if concurrent_output:
            output.write_bytes(b"other render")
        else:
            raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(preview.subprocess, "run", encode)
    expected = FileExistsError if concurrent_output else subprocess.CalledProcessError
    with pytest.raises(expected):
        preview.transcode_preview(source, output, device=preview.DEFAULT_VAAPI_DEVICE, bitrate_kbps=3000)
    assert not list(tmp_path.glob(".preview-*"))
    if concurrent_output:
        assert output.read_bytes() == b"other render"
    else:
        assert not output.exists()
