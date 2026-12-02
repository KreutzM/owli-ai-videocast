"""Prepare the approved text for the existing PES Charon runner."""

import argparse
import json
import math
import re
import subprocess
import wave
from hashlib import sha256
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "google/gemini-3.8-flash-tts"
VOICE = "Charon"
RATE = 24000
INSTRUCTIONS = (
    "Lies den folgenden deutschen Text vollständig und wortgetreu als ruhige, einladende "
    "Hochschulnarration. Zieltempo etwa 140 Wörter pro Minute. "
    "Sprich die mathematischen Buchstaben und Indizes einzeln und deutlich aus. "
    "Kurze Pausen an Satzenden. Keine Ergänzungen und keine Einleitung."
)


def write_json(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def passages():
    script = (HERE / "sprechertext.md").read_text(encoding="utf-8")
    fields = re.split(r"^## ([a-z0-9-]+) · [^\n]+\n", script, flags=re.MULTILINE)
    rows = [
        {"scene": scene, "id": f"{scene}-{index:02}", "text": " ".join(paragraph.split())}
        for scene, body in zip(fields[1::2], fields[2::2], strict=True)
        for index, paragraph in enumerate(re.split(r"\n\s*\n", body.strip()), 1)
    ]
    expected = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))
    if list(dict.fromkeys(row["scene"] for row in rows)) != [scene["id"] for scene in expected["scenes"]]:
        raise ValueError("Sprechertext und Szenenplan haben unterschiedliche Szenen")
    return rows


def prepare(output):
    output.mkdir(parents=True, exist_ok=False)
    rows = passages()
    write_json(output / "source.json", rows)
    for batch in range(2):
        tts = [{"id": row["id"], "text": row["text"], "pauseSeconds": 0,
                "instructions": INSTRUCTIONS, "model": MODEL, "voice": VOICE} for row in rows[batch::2]]
        write_json(output / f"tts-{batch}.json", {"passages": tts, "sections": []})
    print(f"{len(rows)} Passagen, {sum(len(row['text'].split()) for row in rows)} Wörter")

def read_passages(work):
    audio = {}
    for batch in range(2):
        folder = work / f"batch-{batch}"
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        for item in manifest["passages"]:
            identifier = item["id"]
            if identifier in audio or item["model"] != MODEL or item["voice"] != VOICE:
                raise ValueError(f"Unexpected provider response: {identifier}")
            path = folder / item["file"]
            if sha256(path.read_bytes()).hexdigest() != item["audioHash"]:
                raise ValueError(f"WAV checksum changed: {identifier}")
            with wave.open(str(path)) as clip:
                if (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) != (1, 2, RATE):
                    raise ValueError(f"Unexpected WAV layout: {identifier}")
                audio[identifier] = (path, clip.readframes(clip.getnframes()), item["audioHash"])
    return audio


def assemble(work, output):
    rows = json.loads((work / "source.json").read_text(encoding="utf-8"))
    media = read_passages(work)
    if rows != passages() or set(media) != {row["id"] for row in rows}:
        raise ValueError("Provider passages differ from the approved script")
    manifest = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))
    grouped = {key: list(group) for key, group in groupby(rows, key=lambda row: row["scene"])}
    output.mkdir(parents=True, exist_ok=False)
    segments = []
    timeline = []
    with wave.open(str(output / "Denavit-Hartenberg-Charon-DE.wav"), "wb") as target:
        target.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for scene in manifest["scenes"]:
            identifier = scene["id"]
            group = grouped[identifier]
            start, end = [scene[k]*RATE//1000 for k in ("startMs", "endMs")]
            lead = RATE//3
            tail = RATE * (6 if identifier == "planar-table" else 2 if identifier == "outro" else 1)
            gaps = [RATE//2] * (len(group)-1)
            if identifier == "quiz":
                gaps[0] = gaps[2] = 8*RATE
            taken = [media[row["id"]] for row in group]
            sample_count = sum(len(pcm)//2 for _,pcm,_ in taken)
            room = end-start-lead-tail-sum(gaps)
            tempo = math.ceil(sample_count/room*1000)/1000+.01 if sample_count > room else 1.
            if tempo > 1.3:
                raise ValueError(f"Passage tempo exceeds review range: {identifier}")
            if tempo > 1:
                taken = [(path, subprocess.check_output(
                    ["ffmpeg", "-v", "error", "-i", str(path), "-af", f"atempo={tempo}",
                     "-f", "s16le", "-"]), digest) for path,_,digest in taken]
                sample_count = sum(len(pcm)//2 for _,pcm,_ in taken)
            surplus = room-sample_count
            if surplus < 0:
                raise ValueError(f"Scene does not fit: {identifier}")
            # Use spare time after teaching beats and leave a readable hold at the cut.
            if gaps and identifier != "quiz":
                extra = surplus//(len(gaps)+1)
                gaps = [gap+extra for gap in gaps]
            cursor = start+lead
            target.writeframesraw(bytes(2*lead))
            for i, (row, (_,pcm,digest)) in enumerate(zip(group, taken, strict=True)):
                stop = cursor+len(pcm)//2
                segments.append({"start": cursor/RATE, "end": stop/RATE, "text": row["text"]})
                timeline.append({"id": row["id"], "scene": identifier, "startSample": cursor, "endSample": stop,
                                 "tempo": tempo, "originalSha256": digest})
                target.writeframesraw(pcm)
                cursor = stop
                if i < len(gaps):
                    target.writeframesraw(bytes(2*gaps[i]))
                    cursor += gaps[i]
            target.writeframesraw(bytes(2*(end-cursor)))
    write_json(output / "corrected.json", {"segments": segments})
    write_json(output / "timeline.json", timeline)
    print(f"{len(timeline)} Passagen auf {manifest['durationMs']/1000:.3f} s")


def normalize(text):
    return "".join(c for c in text.casefold() if c.isalnum())


def anchors_and_captions(work):
    from owli_pipeline.alignment import group_captions
    from owli_pipeline.subtitles import readable_cues, write_srt

    episode = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))
    words = json.loads((work / "corrected.words.json").read_text(encoding="utf-8"))
    if "".join(w["text"] for w in words) != "".join("".join(row["text"].split()) for row in passages()):
        raise ValueError("Aligned words do not match approved prose")
    storyboard = (HERE / "storyboard.md").read_text(encoding="utf-8")
    fields = re.split(r"^### `([a-z0-9-]+)` [^\n]+\n", storyboard, flags=re.MULTILINE)
    bodies = dict(zip(fields[1::2], fields[2::2], strict=True))
    anchors = {}
    cues = []
    for scene in episode["scenes"]:
        identifier, start, end = (scene[k] for k in ("id", "startMs", "endMs"))
        spoken = [w for w in words if start <= w["startMs"] < end]
        tokens = [normalize(w["text"]) for w in spoken]
        relative = {}
        last = 0
        phrases = [((int(minutes)*60+int(seconds))*1000-start, phrase)
                   for minutes, seconds, phrase in re.findall(
                       r'\*\*(\d\d):(\d\d) „([^“]+)“', bodies[identifier])]
        if identifier == "quiz":
            phrases.extend([(17_000, "Wir verwenden T"), (49_000, "Theta und Alpha")])
        for nominal, phrase in sorted(phrases):
            prefix = [normalize(word) for word in phrase.split()]
            candidate = next((i for i in range(last, len(tokens)) if tokens[i:i+len(prefix)] == prefix), None)
            if candidate is None:
                raise ValueError(f"Anchor missing from reviewed text: {identifier} / {phrase}")
            last = candidate+len(prefix)
            if nominal:
                relative[str(nominal)] = spoken[candidate]["startMs"]-start
        anchors[identifier] = relative
        cues.extend(readable_cues(group_captions(spoken)))
    write_json(work / "anchors.json", anchors)
    write_json(work / "captions.json", cues)
    write_srt(cues, work / "Denavit-Hartenberg-Review-DE.srt")
    print(f"{sum(len(x) for x in anchors.values())} Wortanker, {len(cues)} Untertitelsegmente")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--assemble", type=Path)
    group.add_argument("--review", action="store_true")
    args = parser.parse_args()
    if args.assemble:
        assemble(args.work, args.assemble)
    elif args.review:
        anchors_and_captions(args.work)
    else:
        prepare(args.work)
