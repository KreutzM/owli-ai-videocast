"""Make the short branding review clip from two excerpts of the final publishing MP4."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from owli_pipeline.postbranding import ffmpeg
from owli_pipeline.publishing import read_subtitles
from owli_pipeline.render_provenance import render_artifact, render_inputs
from owli_pipeline.subtitles import write_srt
from publishing_assemble import RENDERS, ROOT, STEM, shift

EXCERPTS = [(0, 12000), (1168000, 1215000)]


def review_clip(source: Path, target: Path) -> None:
    with TemporaryDirectory() as work:
        folder = Path(work)
        for index, (start, end) in enumerate(EXCERPTS):
            length = str((end - start) / 1000)
            ffmpeg("-threads", "1", "-filter_threads", "1", "-ss", str(start / 1000), "-i", str(source),
                   "-t", length, "-map", "0:v:0", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                   "-threads:v", "1", str(folder / f"{index}.mp4"),
                   "-t", length, "-map", "0:a:0", "-c:a", "pcm_s16le", str(folder / f"{index}.wav"))
        manifests = []
        for extension in ("mp4", "wav"):
            manifest = folder / f"{extension}.ffconcat"
            manifest.write_text(f"file 0.{extension}\nfile 1.{extension}\n", encoding="utf-8")
            manifests.append(manifest)
        ffmpeg("-f", "concat", "-safe", "1", "-i", str(manifests[0]), "-f", "concat", "-safe", "1",
               "-i", str(manifests[1]), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
               "-b:a", "128k", "-movflags", "+faststart", str(target))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=RENDERS / "publishing")
    out = parser.parse_args().out.resolve()
    source = out / f"{STEM}.mp4"
    source_srt = source.with_suffix(".srt")
    clip = out / "Industrierobotik-Branding-Pruefclip.mp4"
    inputs = render_inputs(ROOT, [source, source_srt, Path(__file__).resolve()], {"excerptsMs": EXCERPTS})
    render_artifact(clip, inputs, {"type": "branding-preview"}, lambda target: review_clip(source, target))
    cues = read_subtitles(source_srt, 1215)
    result = []
    offset = 0
    for start, end in EXCERPTS:
        selected = [{**cue, "startMs": max(cue["startMs"], start), "endMs": min(cue["endMs"], end)}
                    for cue in cues if cue["startMs"] < end and start < cue["endMs"]]
        result.extend(shift(selected, offset - start))
        offset += end - start
    render_artifact(clip.with_suffix(".srt"), inputs, {"type": "preview-captions"},
                    lambda target: write_srt(result, target))


if __name__ == "__main__":
    main()
