"""Apply the approved funding-audio and subtitle adjustments by stream copy."""

import argparse
import json
import runpy
import shutil
import subprocess
from pathlib import Path

from owli_pipeline.postbranding import ffmpeg, remux_branding_audio
from owli_pipeline.publishing import FPS, _timing, read_subtitles
from owli_pipeline.render_provenance import provenance_path, render_artifact, render_inputs, sha256
from owli_pipeline.subtitles import write_srt
from owli_pipeline.validation import ROOT, load_episode

EP = Path(__file__).resolve().parent
SOURCES = runpy.run_path(str(EP / "publishing-master.py"))
BASELINE = SOURCES["RENDERS"] / "publishing-projektbranding"
STEM = "Denavit-Hartenberg-Publishing-DE"
PROOF = "Denavit-Hartenberg-Branding-Pruefclip"
OUTRO_GAIN_DB = -3.0
BASELINE_HASHES = {
    f"{STEM}.mp4": "d04b5cfab89dcbab995508f7f6cbfe5770b613cbe7847d904cd7fb1d0b79a505",
    f"{STEM}.srt": "5fac874afffc506e70caa847791f4f1504e67ce0e1e77867bef7d6cbf0835bc3",
    f"{PROOF}.mp4": "63acaf9db78f046565b3fc1c33b5319b2fd0bd7d29dcabef8705683fb3df5709",
    "thumbnail.jpg": "fa17cc8828697da7d2ad719c042fa4a5f29f2ad75f34d20ff3a476017e98db98",
}
FUNDING_SHA256 = "3cc79d42ebc62a767473628548b5af646dc98b0bcbb157f5184cb3e1634ad24b"
FUNDING_LINES = (
    "Das Projekt IncluLearn.ai\nan der Technischen Hochschule Mittelhessen",
    "wird aus Mitteln des Europäischen Fonds\nfür regionale Entwicklung und",
    "des Landes Hessen gefördert.\nKofinanziert von der Europäischen Union.",
    "Das Institut für Technik und Informatik\nund das Zentrum für blinde und",
    "sehbehinderte Studierende\nführen das Projekt durch. Assoziierter",
    "Praxispartner ist die\nCarl-Strehl-Schule-Marburg, blista.",
)


def edited_subtitles(source: Path, duration: float, outro_ms: int) -> list[dict]:
    cues = read_subtitles(source, duration)
    main = [cue for cue in cues if cue["startMs"] < outro_ms]
    if len(main) != 201:
        raise ValueError("Unexpected number of teaching cues")
    funding = []
    for cue, text in zip(cues[len(main):], FUNDING_LINES, strict=True):
        if cue["text"].split() != text.split() or max(map(len, text.splitlines())) > 42:
            raise ValueError("Funding subtitle no longer matches the reviewed wording or line limit")
        funding.append({**cue, "text": text})
    return main + funding


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out.resolve()
    manifest = SOURCES["MANIFEST"]
    episode = load_episode(manifest)
    intro, body, outro, total = _timing(episode)
    intro_ms, outro_ms, total_ms = (round(n * 1000 / FPS) for n in (intro, outro, total))
    narration = ROOT / episode["branding"]["narration"]
    master = SOURCES["AUDIO"]
    for path, digest in {**SOURCES["EXPECTED"], narration: FUNDING_SHA256}.items():
        if sha256(path) != digest:
            raise ValueError(f"Different content at approved source {path}")
    for name, digest in BASELINE_HASHES.items():
        path = BASELINE / name
        record = json.loads(provenance_path(path).read_text(encoding="utf-8"))
        if sha256(path) != digest or record["outputSha256"] != digest:
            raise ValueError(f"Different content at reviewed publishing source {path}")
    if out.exists():
        raise FileExistsError(out)
    sources = [Path(__file__).resolve(), manifest, master, narration,
               ROOT / "pipeline/owli_pipeline/postbranding.py"]
    settings = {
        "fps": FPS, "boundaries": [intro, body, outro, total],
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
    }

    def derive(name: str, inputs: list[Path], job: dict, produce) -> None:
        def snapshot():
            return render_inputs(ROOT, [*sources, *inputs], settings)
        render_artifact(out / name, snapshot(), job, produce, confirm_inputs=snapshot)

    prior = BASELINE / f"{STEM}.mp4"
    movie = out / prior.name
    derive(movie.name, [prior, provenance_path(prior)],
           {"kind": "video-stream-copy", "outroGainDb": OUTRO_GAIN_DB},
           lambda dest: remux_branding_audio(dest, prior, master, intro_ms=intro_ms, outro_ms=outro_ms,
                                             narration=narration, total_ms=total_ms, outro_gain_db=OUTRO_GAIN_DB))
    prior_captions = prior.with_suffix(".srt")
    cues = edited_subtitles(prior_captions, total / FPS, outro_ms)
    derive(prior_captions.name, [prior_captions, provenance_path(prior_captions)],
           {"kind": "funding-line-breaks", "cues": 6, "lineLength": 42}, lambda dest: write_srt(cues, dest))
    artwork = BASELINE / "thumbnail.jpg"
    derive(artwork.name, [artwork, provenance_path(artwork)],
           {"kind": "unchanged-image"}, lambda dest: shutil.copyfile(artwork, dest))

    proof = BASELINE / f"{PROOF}.mp4"
    start, end = body // FPS - 7, total // FPS
    preview_duration = 12 + end - start
    audio_graph = (
        "[1:a]atrim=duration=12,asetpts=PTS-STARTPTS[head];"
        f"[2:a]atrim=duration={end-start},asetpts=PTS-STARTPTS[tail];"
        f"[head][tail]concat=n=2:v=0:a=1,atrim=duration={preview_duration}[a]"
    )
    derive(proof.name, [proof, provenance_path(proof), movie, provenance_path(movie)],
           {"kind": "preview-video-stream-copy", "intervals": [[0, 12], [start, end]]},
           lambda dest: ffmpeg("-i", str(proof), "-t", "12", "-i", str(movie), "-ss", str(start), "-i", str(movie),
                               "-filter_complex_threads", "1", "-filter_complex", audio_graph,
                               "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                               "-movflags", "+faststart", str(dest)))
    cuts = [(0, 12000, 0), (start * 1000, total_ms, 12000)]
    excerpts = [{**cue, "startMs": max(cue["startMs"], a) - a + shift,
                 "endMs": min(cue["endMs"], b) - a + shift}
                for a, b, shift in cuts for cue in cues if cue["startMs"] < b and a < cue["endMs"]]
    final_captions = out / prior_captions.name
    derive(f"{PROOF}.srt", [final_captions, provenance_path(final_captions)],
           {"kind": "preview-captions", "intervals": [[0, 12], [start, end]]},
           lambda dest: write_srt(excerpts, dest))


if __name__ == "__main__":
    main()
