"""Allocate readable external captions from reviewed WhisperX word times."""

import argparse
import json
from pathlib import Path

from owli_pipeline.subtitles import write_srt


def wrap(tokens):
    line = " ".join(tokens)
    if len(line) <= 42:
        return line
    pairs = [(" ".join(tokens[:i]), " ".join(tokens[i:])) for i in range(1, len(tokens))]
    fits = [(a, b) for a, b in pairs if max(len(a), len(b)) <= 42]
    if fits:
        return "\n".join(min(fits, key=lambda pair: abs(len(pair[0])-len(pair[1]))))
    return None


def partition(words, scene_end):
    """Choose line breaks and limited trailing reading time, preserving every word."""
    n = len(words)
    scores = [float("inf")]*n+[0.]
    chosen = [None]*n
    for i in reversed(range(n)):
        start = words[i]["startMs"]
        tokens = []
        for j in range(i, n):
            if j > i and words[j]["startMs"] - words[j-1]["endMs"] > 660:
                break
            speech_end = words[j]["endMs"]
            tokens.append(words[j]["text"])
            if speech_end-start > 6100 or sum(len(token) for token in tokens)+len(tokens)-1 > 85:
                break
            text = wrap(tokens)
            if text is None:
                continue
            length = len(" ".join(tokens))
            next_word = words[j+1]["startMs"] if j+1 < n else scene_end
            wanted = max(1000, round(length*1000/19), speech_end-start)
            end = min(start+wanted, next_word, speech_end+600, start+6300)
            if end < speech_end or end <= start:
                continue
            duration = (end-start)/1000
            punctuation = tokens[-1].endswith((".", "!", "?", ":", ","))
            score = (2.8 + (0 if punctuation else 1.8)
                     + 48*max(0, 1-duration)**2
                     + 4*max(0, length/duration-19)**2 + scores[j+1])
            if score < scores[i]:
                scores[i] = score
                chosen[i] = (j+1, {"startMs": start, "endMs": end, "text": text})
    i = 0
    while i<n:
        if chosen[i] is None:
            raise ValueError(f"No readable subtitle starts at {words[i]}")
        i, cue = chosen[i]
        yield cue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("words", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    words = json.loads(args.words.read_text(encoding="utf-8"))
    scenes = json.loads(args.manifest.read_text(encoding="utf-8"))["scenes"]
    result = []
    for scene in scenes:
        start, end = scene["startMs"], scene["endMs"]
        result.extend(partition([w for w in words if start <= w["startMs"] < end], end))
    if " ".join(w["text"] for w in words) != " ".join(" ".join(c["text"].split()) for c in result):
        raise ValueError("SRT changed the approved words")
    if args.output.exists() or args.output.with_suffix(".json").exists():
        raise FileExistsError(args.output)
    write_srt(result, args.output)
    args.output.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"{len(result)} separate, time-aligned cues")


if __name__ == "__main__":
    main()
