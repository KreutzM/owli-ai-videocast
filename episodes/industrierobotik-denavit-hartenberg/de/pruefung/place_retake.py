"""Match a checked same-text retake to the existing visual word anchor."""

import argparse
import json
from pathlib import Path

from narration_patch import RATE, pcm, write_wave


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checked",type=Path)
    parser.add_argument("picture_clock",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    filename="Denavit-Hartenberg-Charon-DE.wav"
    timeline=load(args.checked/"timeline.json")
    corrected=load(args.checked/"corrected.json")
    words=load(args.checked/"corrected.words.json")
    source_anchors=load(args.checked/"anchors.json")
    target_anchors=load(args.picture_clock)
    difference=target_anchors["homogeneous"]["20000"]-source_anchors["homogeneous"]["20000"]
    index=next(i for i,row in enumerate(timeline) if "retakeSha256" in row)
    item=timeline[index]
    start,end=item["startSample"],item["endSample"]
    offset=difference*RATE//1000
    new_start,new_end=start+offset,end+offset
    if not timeline[index-1]["endSample"] <= new_start < new_end <= timeline[index+1]["startSample"]:
        raise ValueError("Retake would overlap a neighboring passage")
    segment=corrected["segments"][index]
    segment.update(start=new_start/RATE,end=new_end/RATE)
    item.update(startSample=new_start,endSample=new_end,pictureOffsetMs=difference)
    for word in words:
        if start*1000/RATE <= word["startMs"] and word["endMs"] <= end*1000/RATE:
            for key in ("startMs","endMs"):
                word[key]+=difference
    audio=bytearray(pcm(args.checked/filename))
    take=bytes(audio[2*start:2*end])
    audio[2*start:2*end]=bytes(2*(end-start))
    audio[2*new_start:2*new_end]=take
    write_wave(args.output/filename,audio)
    for name,value in (("timeline",timeline),("corrected",corrected),("corrected.words",words)):
        save(args.output/f"{name}.json",value)
    print(f"Retake placement adjusted by {difference} ms, with identical scene boundaries")


if __name__=="__main__":
    main()
