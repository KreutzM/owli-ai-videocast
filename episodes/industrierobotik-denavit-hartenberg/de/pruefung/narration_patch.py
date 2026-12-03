"""Replace one approved take in its existing slot and restore output headroom."""

import argparse
import json
import subprocess
import wave
from hashlib import sha256
from pathlib import Path

RATE = 24000


def pcm(path):
    with wave.open(str(path)) as clip:
        if (clip.getnchannels(),clip.getsampwidth(),clip.getframerate()) != (1,2,RATE):
            raise ValueError(f"Unexpected audio layout: {path}")
        return clip.readframes(clip.getnframes())


def write_wave(path,data):
    if path.exists():
        raise FileExistsError(path)
    with wave.open(str(path),"wb") as target:
        target.setparams((1,2,RATE,0,"NONE","not compressed"))
        target.writeframes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    parser.add_argument("retake",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    filename="Denavit-Hartenberg-Charon-DE.wav"
    timeline=json.loads((args.original/"timeline.json").read_text())
    text=json.loads((args.original/"corrected.json").read_text())
    picked,=json.loads((args.retake/"manifest.json").read_text())["passages"]
    index=next(i for i,row in enumerate(timeline) if row["id"]==picked["id"])
    row=timeline[index]
    approved=text["segments"][index]["text"]
    if picked["text"]!=approved or (picked["model"],picked["voice"])!=("google/gemini-3.8-flash-tts","Charon"):
        raise ValueError("Retake differs from approved content and voice")
    path=args.retake/picked["file"]
    digest=sha256(path.read_bytes()).hexdigest()
    if digest!=picked["audioHash"]:
        raise ValueError("Retake fingerprint changed")
    start,end=row["startSample"],row["endSample"]
    old_length=end-start
    source=pcm(path)
    needed_tempo=max(1., (len(source)//2)/(old_length-RATE//12))
    if needed_tempo>1.3:
        raise ValueError("Retake exceeds the available slot")
    cache = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-af", f"atempo={needed_tempo:.6f}",
         "-f", "s16le", "-"],
    )
    if len(cache)>2*old_length:
        raise ValueError("Retake still does not fit the slot")
    original=pcm(args.original/filename)
    revised=original[:start*2]+cache.ljust(old_length*2,b"\0")+original[end*2:]
    row.update(retakeSha256=digest, retakeTempo=needed_tempo)
    intermediate=args.output/"Charon-Retake-PCM.wav"
    write_wave(intermediate,revised)
    processed=bytearray(subprocess.check_output(
        ["ffmpeg","-v","error","-threads","2","-i",str(intermediate),
         "-af","adeclip=w=25,volume=-3dB","-f","s16le","-"]))
    if len(processed)!=len(revised):
        raise ValueError("Peak treatment changed the sample clock")
    cursor=0
    for item in timeline:
        start,end=[2*item[key] for key in ("startSample","endSample")]
        processed[cursor:start]=bytes(start-cursor)
        cursor=end
    processed[cursor:]=bytes(len(processed)-cursor)
    write_wave(args.output/filename,processed)
    for name,value in (("timeline",timeline),("corrected",text)):
        (args.output/f"{name}.json").write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n")
    print(f"Retake {picked['id']}, exact slot retained. Tempo {needed_tempo:.4f}.")


if __name__=="__main__":
    main()
