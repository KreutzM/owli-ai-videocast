"""Add the checked Charon master, optionally replacing a damaged video frame."""

import argparse
import json
import subprocess
from pathlib import Path

from owli_pipeline.render_provenance import provenance_path, render_artifact, render_inputs, sha256
from owli_pipeline.validation import ROOT


def packet_hash(path):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"],
        text=True,
    ).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("picture", type=Path)
    parser.add_argument("narration", type=Path)
    parser.add_argument("subtitles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frame", type=int, help="Zero-based index of a damaged frame")
    parser.add_argument("--replacement", type=Path, help="Rerendered PNG at the original frame size")
    args = parser.parse_args()
    if (args.frame is None) != (args.replacement is None) or (args.frame is not None and args.frame < 0):
        parser.error("--frame and --replacement must be used together with a nonnegative index")
    args.picture = args.picture.resolve()
    args.narration = args.narration.resolve()
    source_record = provenance_path(args.picture)
    recorded = json.loads(source_record.read_text())
    if recorded["outputSha256"] != sha256(args.picture):
        raise ValueError("The rendered input differs from its provenance")
    paths = [args.picture, source_record, args.narration, args.subtitles.resolve(),
             Path(__file__).resolve(), *(args.narration.parent / name for name in
                                        ("timeline.json", "corrected.words.json", "anchors.json"))]
    flags = ["-i", str(args.picture), "-i", str(args.narration)]
    job = {"kind": "mux"}
    if args.replacement is None:
        job["videoPacketHash"] = packet_hash(args.picture)
        flags.extend(["-map", "0:v:0", "-c:v", "copy"])
    else:
        replacement = args.replacement.resolve()
        job["replacedFrame"] = args.frame
        paths.append(replacement)
        # Match the full-range BT.601 decoder output of the Remotion JPEG render.
        frame_filter = ("[2:v]scale=out_range=pc:out_color_matrix=bt601,format=yuvj420p[replacement];"
                        f"[0:v][replacement]blend=all_expr=B:enable='eq(n,{args.frame})'[video]")
        flags.extend(["-i", str(replacement), "-filter_complex_threads", "1", "-filter_complex", frame_filter,
                      "-map", "[video]", "-c:v", "libx264", "-threads:v", "4", "-preset", "veryfast", "-crf", "14"])
    flags.extend(["-map", "1:a:0", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart"])
    job["flags"] = flags
    settings = {"ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]}

    def snapshot():
        return render_inputs(ROOT, paths, settings)

    def combine(target):
        subprocess.run(["ffmpeg", "-v", "error", "-n", *flags, str(target)], check=True)
        if args.replacement is None and packet_hash(target) != job["videoPacketHash"]:
            raise ValueError("The mux changed the H.264 bitstream")

    result = render_artifact(args.output.resolve(), snapshot(), job, combine, snapshot)
    print(result["outputSha256"], args.output)


if __name__=="__main__":
    main()
