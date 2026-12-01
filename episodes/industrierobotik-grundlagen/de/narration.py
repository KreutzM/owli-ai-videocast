"""Prepare and assemble the approved German script using the existing PES TTS runner."""

from __future__ import annotations

import argparse
import json
import re
import wave
from hashlib import sha256
from itertools import groupby
from pathlib import Path

from owli_pipeline.alignment import group_captions
from owli_pipeline.subtitles import readable_cues, write_srt

EPISODE = Path(__file__).resolve().parent
MODEL = "google/gemini-3.8-flash-tts"
VOICE = "Charon"
RATE = 24000
INSTRUCTIONS = (
    "Lies den Text wortgetreu und nur als gesprochene deutsche Hochschulnarration. "
    "Stimme ruhig, natürlich, einladend. Etwa 139 Wörter pro Minute. "
    "Klare Fachwort- und Buchstabenaussprache. Kleine Sprechpausen an Satzenden. Keine Ergänzungen."
)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(work):
    timings = json.loads((EPISODE / "timings.example.json").read_text(encoding="utf-8"))
    script = (EPISODE / "sprechertext.md").read_text(encoding="utf-8")
    sections = re.split(r"^## ([a-z0-9]+) · [^\n]+\n", script, flags=re.MULTILINE)
    rows = []
    for scene, body in zip(sections[1::2], sections[2::2], strict=True):
        index = 0
        for paragraph in re.split(r"\n\s*\n", body.strip()):
            if paragraph.startswith("["):
                rows[-1]["regiepause"] = True
                continue
            index += 1
            rows.append({"scene": scene, "id": f"{scene}-{index:02}",
                         "text": " ".join(paragraph.split()), "regiepause": False})
    if list(dict.fromkeys(row["scene"] for row in rows)) != list(timings):
        raise ValueError("Sprechertext und Szenenplan haben unterschiedliche Szenen")
    work.mkdir(parents=True, exist_ok=True)
    write_json(work / "source.json", rows)
    for batch in range(3):
        selected = rows[batch::3]
        tts = [{"id": row["id"], "text": row["text"], "pauseSeconds": 0,
                "instructions": INSTRUCTIONS, "model": MODEL, "voice": VOICE} for row in selected]
        write_json(work / f"tts-{batch}.json", {"passages": tts, "sections": []})
    return len(rows)


def load_passages(work):
    passages = {}
    for batch in range(3):
        directory = work / f"batch-{batch}"
        data = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        for item in data["passages"]:
            if item["model"] != MODEL or item["voice"] != VOICE or item["id"] in passages:
                raise ValueError(f"Unexpected TTS configuration or duplicate passage: {item['id']}")
            path = directory / item["file"]
            if sha256(path.read_bytes()).hexdigest() != item["audioHash"]:
                raise ValueError(f"Different provider audio: {path}")
            with wave.open(str(path)) as wav:
                if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (RATE, 1, 2):
                    raise ValueError(f"Unexpected PCM layout: {path}")
                audio = wav.readframes(wav.getnframes())
            passages[item["id"]] = (item, audio)
    return passages


def assemble(work, destination, timing_path):
    rows = json.loads((work / "source.json").read_text(encoding="utf-8"))
    nominal = json.loads(timing_path.read_text(encoding="utf-8"))
    passages = load_passages(work)
    episodes = []
    for scene, group in groupby(rows, key=lambda row: row["scene"]):
        paragraphs = list(group)
        lead = 450 if scene != "intro" else 550
        trailing = 900 if scene != "outro" else 3200
        gap_weights = [2 if row["regiepause"] else 1 for row in paragraphs[:-1]]
        spans = [passages[row["id"]][1] for row in paragraphs]
        min_ms = (sum(len(span) // 2 for span in spans) + RATE // 1000 - 1) // (RATE // 1000)
        min_ms += lead + trailing + 400 * sum(gap_weights)
        episodes.append([scene, paragraphs, spans, lead, trailing, gap_weights, min_ms])

    # Keep the nominal total. Give time to dense sections before distributing pauses.
    timings = {scene: max(nominal[scene], minimum)
               for scene, _, _, _, _, _, minimum in episodes}
    overshoot = sum(timings.values()) - sum(nominal.values())
    for scene, _, _, _, _, _, minimum in sorted(episodes, key=lambda row: timings[row[0]] - row[-1], reverse=True):
        reduction = min(overshoot, timings[scene] - minimum)
        timings[scene] -= reduction
        overshoot -= reduction
    if overshoot or sum(timings.values()) > 1_200_000:
        raise ValueError("Spoken source exceeds the available pause and runtime budget")

    def at_ms(ms):
        return ms * (RATE // 1000)

    cursor = 0
    segments = []
    timeline = []
    with wave.open(str(destination), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for scene, paragraphs, spans, lead, tail, weights, minimum in episodes:
            frames = at_ms(timings[scene])
            remaining = frames - sum(len(span) // 2 for span in spans) - at_ms(lead + tail)
            # Place surplus time at the visual beats. The joint-vector card has a longer hold.
            internal = min(remaining, at_ms(2200 * sum(weights)))
            if weights and scene != "axes":
                internal = max(internal, remaining - at_ms(4600))
            initial = cursor
            output.writeframesraw(bytes(2 * at_ms(lead)))
            cursor += at_ms(lead)
            for i, (paragraph, span) in enumerate(zip(paragraphs, spans, strict=True)):
                item, _ = passages[paragraph["id"]]
                start = cursor
                output.writeframesraw(span)
                cursor += len(span) // 2
                segments.append({"start": start / RATE, "end": cursor / RATE, "text": paragraph["text"]})
                timeline.append({"scene": scene, "id": paragraph["id"], "startSample": start,
                                 "endSample": cursor, "audioHash": item["audioHash"]})
                if i < len(weights):
                    gap = internal * weights[i] // sum(weights)
                    output.writeframesraw(bytes(2 * gap))
                    cursor += gap
            output.writeframesraw(bytes(2 * (initial + frames - cursor)))
            cursor = initial + frames
    write_json(destination.parent / "timings.json", timings)
    write_json(destination.parent / "corrected.json", {"segments": segments})
    write_json(destination.parent / "timeline.json", timeline)
    return timings


def cue_points(work):
    timings = json.loads((work / "timings.json").read_text(encoding="utf-8"))
    words = json.loads((work / "corrected.words.json").read_text(encoding="utf-8"))
    phrases = {
        "axes": ("Achse eins dreht", "Achse zwei kippt", "von Achse drei bewegt",
                 "Achse vier dreht", "Achse fünf knickt", "Achse sechs verdreht", "Ein einzelner Gelenkwinkel"),
        "dh": ("Zuerst drehen", "Dann verschieben", "Als Drittes", "Zuletzt drehen"),
        "chain": ("Sichtbar bleiben",),
        "tcp": ("In der homogenen",),
        "fk2r": ("Jedes Glied trägt",),
        "ik6r": ("überlagerten Konfigurationen", "Die numerische inverse Kinematik"),
        "singularity": ("auf derselben Geraden",),
        "trajectory": ("Die Winkel und Geschwindigkeitskurven",),
        "finale": ("Die Planung bestimmt",),
    }
    cues = {}
    start = 0
    for scene, duration in timings.items():
        local = [word for word in words if start <= word["startMs"] < start + duration]
        if scene in phrases:
            tokens = []
            clocks = []
            for word in local:
                parts = re.findall(r"\w+", word["text"].lower())
                tokens.extend(parts)
                clocks.extend([word["startMs"] - start] * len(parts))
            markers = []
            offset = 0
            for phrase in phrases[scene]:
                needle = re.findall(r"\w+", phrase.lower())
                match = next((i for i in range(offset, len(tokens)) if tokens[i:i+len(needle)] == needle), None)
                if match is None:
                    raise ValueError(f"No aligned cue for {scene}: {phrase}")
                markers.append(clocks[match])
                offset = match + len(needle)
            if markers != sorted(set(markers)) or markers[0] <= 0 or markers[-1] >= duration:
                raise ValueError(f"Invalid choreography clock for {scene}")
            cues[scene] = markers
        start += duration
    write_json(work / "cues.json", cues)
    return cues


def review_subtitles(work, output):
    timings = json.loads((work / "timings.json").read_text(encoding="utf-8"))
    words = json.loads((work / "corrected.words.json").read_text(encoding="utf-8"))
    cues = []
    start = 0
    for duration in timings.values():
        end = start + duration
        local = [word for word in words if start <= word["startMs"] < end]
        wrapped = readable_cues(group_captions(local))
        fixed = []
        for cue in wrapped:
            if all(len(line) <= 42 for line in cue["text"].splitlines()):
                fixed.append(cue)
                continue
            matching = [word for word in local if cue["startMs"] <= word["startMs"] < cue["endMs"]]
            split = min(range(1, len(matching)), key=lambda i: abs(
                2*sum(len(word["text"])+1 for word in matching[:i])
                - sum(len(word["text"])+1 for word in matching)
            ))
            for part in (matching[:split], matching[split:]):
                fixed.extend(readable_cues([{
                    "startMs": part[0]["startMs"], "endMs": part[-1]["endMs"],
                    "text": " ".join(item["text"] for item in part),
                }]))
        joined = []
        for cue in fixed:
            if joined:
                previous = joined[-1]
                gap = cue["startMs"] - previous["endMs"]
                span = cue["endMs"] - previous["startMs"]
                shortest = min(x["endMs"] - x["startMs"] for x in (previous, cue))
                if shortest < 850 and gap <= 350 and span <= 5500:
                    candidate, = readable_cues([{
                        **previous, "endMs": cue["endMs"],
                        "text": " ".join((previous["text"] + " " + cue["text"]).split()),
                    }])
                    if all(len(line) <= 42 for line in candidate["text"].splitlines()):
                        joined[-1] = candidate
                        continue
            joined.append(cue)
        for index, cue in enumerate(joined):
            limit = joined[index + 1]["startMs"] if index + 1 < len(joined) else end
            desired = cue["startMs"] + max(900, round(len(cue["text"])*1000/18))
            cue["endMs"] = max(cue["endMs"], min(limit, desired, cue["endMs"] + 850))
        cues.extend(joined)
        start = end
    assert " ".join(cue["text"] for cue in cues).split() == [word["text"] for word in words]
    write_json(work / "review-captions.json", cues)
    write_srt(cues, output)
    return len(cues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--assemble", type=Path)
    parser.add_argument("--cues", action="store_true", help="Derive choreography from approved aligned words")
    parser.add_argument("--subtitles", type=Path, help="Write separate readable review subtitles")
    parser.add_argument("--timings", type=Path, default=EPISODE / "timings.example.json")
    args = parser.parse_args()
    if args.assemble:
        print(json.dumps(assemble(args.work, args.assemble, args.timings), ensure_ascii=False))
    elif args.cues:
        print(json.dumps(cue_points(args.work), ensure_ascii=False))
    elif args.subtitles:
        print(f"{review_subtitles(args.work, args.subtitles)} review captions")
    else:
        print(f"{prepare(args.work)} narration passages")


if __name__ == "__main__":
    main()
