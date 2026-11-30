"""Conservative geometric screening at sampled robot poses."""

from __future__ import annotations

import math
import struct
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from .robotics import (
    Chain,
    column,
    cross,
    direction,
    dot,
    eye,
    mul,
    norm,
    origin,
    position,
    rotation,
)


@dataclass(frozen=True)
class Box:
    center: tuple[float, float, float]
    size: tuple[float, float, float]

    def transformed(self, pose):
        center = tuple(x + p for x, p in zip(direction(pose, self.center), position(pose), strict=True))
        axes = tuple(tuple(column(pose, i)) for i in range(3))
        return OrientedBox(center, axes, tuple(d / 2 for d in self.size))


@dataclass(frozen=True)
class OrientedBox:
    center: tuple[float, float, float]
    axes: tuple[tuple[float, ...], ...]
    half_size: tuple[float, float, float]

    def separation(self, other: OrientedBox) -> float:
        """Positive result is a lower bound on distance. Overlap is inconclusive for meshes."""
        delta = tuple(b - a for a, b in zip(self.center, other.center, strict=True))
        axes = [*self.axes, *other.axes, *(cross(a, b) for a in self.axes for b in other.axes)]
        extents = (*zip(self.axes, self.half_size, strict=True),
                   *zip(other.axes, other.half_size, strict=True))
        return max(
            (abs(dot(delta, axis)) - sum(h * abs(dot(local, axis)) for local, h in extents)) / length
            for axis in axes if (length := norm(axis)) > 1e-10
        )


def stl_bounds(path: Path, scale: tuple[float, ...]) -> Box:
    contents = path.read_bytes()
    if len(contents) < 84:
        raise ValueError(f"Incomplete binary STL: {path}")
    count, = struct.unpack_from("<I", contents, 80)
    if count == 0 or len(contents) != 84 + 50 * count:
        raise ValueError(f"Invalid binary STL triangle count: {path}")
    low, high = [math.inf] * 3, [-math.inf] * 3
    for triangle in struct.iter_unpack("<12fH", contents[84:]):
        for i in range(3):
            values = [triangle[j] * scale[i] for j in range(3 + i, 12, 3)]
            if not all(math.isfinite(value) for value in values):
                raise ValueError(f"Non-finite STL coordinate: {path}")
            low[i] = min(low[i], *values)
            high[i] = max(high[i], *values)
    return Box(tuple((a + b) / 2 for a, b in zip(low, high, strict=True)),
               tuple(b - a for a, b in zip(low, high, strict=True)))


def collision_boxes(urdf: Path, chain: Chain):
    """Load one link-local bound for each of the seven URDF collision meshes."""
    links = {link.get("name"): link for link in ET.parse(urdf).getroot().findall("link")}
    result = {}
    for name in (chain.joints[0].parent, *(joint.child for joint in chain.joints)):
        collision, = links[name].findall("collision")
        mesh = collision.find("geometry/mesh")
        scale = tuple(map(float, mesh.get("scale", "1 1 1").split()))
        placement = collision.find("origin")
        pose = eye() if placement is None else origin(
            [float(x) for x in placement.get("xyz", "0 0 0").split()],
            [float(x) for x in placement.get("rpy", "0 0 0").split()],
        )
        result[name] = (stl_bounds(urdf.parent / mesh.attrib["filename"], scale), pose)
    return result


def placed_collision_boxes(chain: Chain, boxes, q, pivots):
    result = {chain.joints[0].parent: boxes[chain.joints[0].parent][0].transformed(
        boxes[chain.joints[0].parent][1]
    )}
    for joint, pivot, angle in zip(chain.joints, pivots, q, strict=True):
        bounds, placement = boxes[joint.child]
        result[joint.child] = bounds.transformed(mul(mul(pivot, rotation(joint.axis, angle)), placement))
    return result
