"""Check the real exported GLB clocks, velocities and camera bounds."""

import argparse
import json
import math
import struct
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

from owli_pipeline.validation import ROOT


def read_animation(path):
    data = path.read_bytes()
    assert data[:4] == b"glTF"
    size, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError(f"No JSON header: {path}")
    doc = json.loads(data[20:20+size])
    offset = 28+size

    def inside(i, elements):
        accessor = doc["accessors"][i]
        view = doc["bufferViews"][accessor["bufferView"]]
        assert accessor["componentType"] == 5126 and not view.get("byteStride")
        first = offset+view.get("byteOffset",0)+accessor.get("byteOffset",0)
        values = struct.unpack_from("<"+"f"*(accessor["count"]*elements),data,first)
        return [values[k:k+elements] for k in range(0,len(values),elements)]

    tracks = []
    motion = doc["animations"][0]
    for channel in motion["channels"][:6]:
        assert channel["target"]["path"] == "rotation"
        sampler = motion["samplers"][channel["sampler"]]
        tracks.append((inside(sampler["input"],1),inside(sampler["output"],4)))
    camera, = doc["scenes"][0]["extras"]["framing"]
    return tracks,camera


def difference(a,b):
    dot = sum(x*y for x,y in zip(a,b,strict=True))/(math.hypot(*a)*math.hypot(*b))
    return 2*math.acos(min(1.,abs(dot)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    args = parser.parse_args()
    urdf = ET.parse(ROOT/"assets/models/abb-irb2400/abb-irb2400.urdf")
    limits = [float(j.find("limit").attrib["velocity"]) for j in urdf.getroot().findall("joint")
              if j.attrib["type"]=="revolute"]
    plan = json.loads((args.assets/"plan.json").read_text())
    output = {}
    for scene, span in plan["scenes"]:
        tracks,camera=read_animation(args.assets/f"{scene}.glb")
        errors=[]; highest=0.
        assert len(tracks)==len(limits)==6
        for (samples,poses),limit in zip(tracks,limits,strict=True):
            expected=[*plan["motionTimes"][scene][scene],span+.1]
            times=[s[0] for s in samples]
            errors.extend(abs(a-b) for a,b in zip(times,expected,strict=True))
            for (p0,p1),(t0,t1) in zip(pairwise(poses),pairwise(times),strict=True):
                speed=difference(p0,p1)/(t1-t0)
                assert speed <= limit+1e-5
                highest=max(highest,speed)
        assert max(errors) < 1e-5
        assert max(camera["maxNdcX"],camera["maxNdcY"]) < .87
        output[scene]={"maxKeyTimeErrorMs":1000*max(errors),"maxJointSpeedDegPerS":math.degrees(highest),
                       "framingSamples":camera["samples"],"maxNdcX":camera["maxNdcX"],"maxNdcY":camera["maxNdcY"]}
    print(json.dumps(output,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
