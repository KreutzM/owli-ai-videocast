"""Geometric teaching model for a serial 6R robot; metres, radians, column vectors.

Pure Python, no renderer or numerical package. Not a real-time or safety controller.
"""
from __future__ import annotations

import math
import random
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def norm(a):
    return math.sqrt(dot(a, a))


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def sub(a, b):
    return [x-y for x, y in zip(a, b, strict=True)]


def mul(a, b):
    return [[dot(row, col) for col in zip(*b)] for row in a]


def eye():
    return [[float(i == j) for j in range(4)] for i in range(4)]


def translation(p):
    t = eye()
    for i, x in enumerate(p):
        t[i][3] = x
    return t


def rotation(axis, angle):
    x, y, z = [v/norm(axis) for v in axis]
    c, s = math.cos(angle), math.sin(angle)
    d = 1-c
    return [[c+x*x*d, x*y*d-z*s, x*z*d+y*s, 0],
            [y*x*d+z*s, c+y*y*d, y*z*d-x*s, 0],
            [z*x*d-y*s, z*y*d+x*s, c+z*z*d, 0],
            [0, 0, 0, 1]]


def origin(xyz, rpy):
    r, p, y = rpy
    return mul(translation(xyz), mul(rotation([0, 0, 1], y),
               mul(rotation([0, 1, 0], p), rotation([1, 0, 0], r))))


def position(t):
    return [t[i][3] for i in range(3)]


def column(t, i):
    return [t[j][i] for j in range(3)]


def direction(t, v):
    return [dot(row[:3], v) for row in t[:3]]


@dataclass(frozen=True)
class Joint:
    name: str
    parent: str
    child: str
    xyz: tuple
    rpy: tuple
    axis: tuple
    lower: float
    upper: float
    velocity: float


@dataclass(frozen=True)
class Chain:
    joints: tuple[Joint, ...]
    tool: list

    def frames(self, q):
        if len(q) != len(self.joints) or not all(math.isfinite(x) for x in q):
            raise ValueError("Invalid joint vector")
        t = eye()
        pivots = []
        for j, angle in zip(self.joints, q, strict=True):
            t = mul(t, origin(j.xyz, j.rpy))
            pivots.append(t)
            t = mul(t, rotation(j.axis, angle))
        return pivots, mul(t, self.tool)

    def fk(self, q):
        return self.frames(q)[1]

    def jacobian(self, q):
        pivots, tcp = self.frames(q)
        p = position(tcp)
        cols = []
        for j, t in zip(self.joints, pivots, strict=True):
            a = direction(t, [x/norm(j.axis) for x in j.axis])
            cols.append(cross(a, sub(p, position(t))) + a)
        return [list(row) for row in zip(*cols)]

    def valid(self, q):
        return len(q) == len(self.joints) and all(
            j.lower <= v <= j.upper for j, v in zip(self.joints, q, strict=True))


def load_irb(path: Path, tcp_offset=0.0):
    root = ET.parse(path).getroot()
    joints = {j.attrib["name"]: j for j in root.findall("joint")}

    def triple(element, name, default="0 0 0"):
        return tuple(map(float, element.get(name, default).split())) if element is not None else (0., 0., 0.)

    chain = []
    parent = "base_link"
    for i in range(1, 7):
        j = joints[f"joint_{i}"]
        child = j.find("child").attrib["link"]
        if j.get("type") != "revolute" or j.find("parent").get("link") != parent:
            raise ValueError("Unexpected serial IRB topology")
        lim = j.find("limit")
        axis = triple(j.find("axis"), "xyz")
        if norm(axis) < 1e-12:
            raise ValueError("Zero joint axis")
        chain.append(Joint(j.get("name"), parent, child, triple(j.find("origin"), "xyz"),
                           triple(j.find("origin"), "rpy"), axis,
                           float(lim.get("lower")), float(lim.get("upper")), float(lim.get("velocity"))))
        parent = child
    tool = joints["joint_6-tool0"]
    if tool.get("type") != "fixed" or tool.find("parent").get("link") != parent:
        raise ValueError("Unexpected tool0 transform")
    fixed = origin(triple(tool.find("origin"), "xyz"), triple(tool.find("origin"), "rpy"))
    return Chain(tuple(chain), mul(fixed, translation([0, 0, tcp_offset])))


# (angle offset, d, a, alpha) for the versioned model's classical DH frames.
IRB2400_DH = (
    (0, .615, .1, -math.pi/2), (-math.pi/2, 0, .705, 0), (0, 0, .135, -math.pi/2),
    (0, .755, 0, math.pi/2), (0, 0, 0, -math.pi/2), (0, .085, 0, 0),
)


def dh_frames(q):
    """Classical DH frames of the committed IRB model, expressed in the base."""
    t = eye()
    frames = []
    for (offset, d, a, alpha), angle in zip(IRB2400_DH, q, strict=True):
        t = mul(t, mul(rotation([0, 0, 1], angle+offset),
                   mul(translation([0, 0, d]), mul(translation([a, 0, 0]), rotation([1, 0, 0], alpha)))))
        frames.append(t)
    return frames


def dh_fk(q, tcp_offset=0.0):
    """Classical DH TCP pose. The fixed frame 6 -> tool0 transform is Rz(pi)."""
    return mul(dh_frames(q)[-1], mul(rotation([0, 0, 1], math.pi), translation([0, 0, tcp_offset])))


def orientation_error(current, goal):
    # World-frame axis times angle. Explicitly reject the antipodal ambiguity.
    v = [0., 0., 0.]
    trace = 0.
    for i in range(3):
        a, b = column(current, i), column(goal, i)
        trace += dot(a, b)
        v = [x+y/2 for x, y in zip(v, cross(a, b), strict=True)]
    theta = math.atan2(norm(v), max(-1., min(1., (trace-1)/2)))
    if norm(v) < 1e-10:
        if theta > 1:
            raise ValueError("Antipodal orientation: choose another IK seed")
        return v
    return [x*theta/norm(v) for x in v]


def solve_linear(a, b):
    m = [list(row)+[v] for row, v in zip(a, b, strict=True)]
    n = len(b)
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(m[i][k]))
        m[k], m[pivot] = m[pivot], m[k]
        d = m[k][k]
        if abs(d) < 1e-14:
            raise ValueError("Singular system")
        m[k] = [v/d for v in m[k]]
        for i in range(n):
            if i != k:
                f = m[i][k]
                m[i] = [x-f*y for x, y in zip(m[i], m[k], strict=True)]
    return [row[-1] for row in m]


def ik(chain, goal, seed, *, max_iter=160, damping=.015, length_scale=.4):
    """Local damped least-squares IK. Failure is explicit, not proof of unreachability."""
    q = list(seed)
    if not chain.valid(q):
        raise ValueError("Seed outside limits")
    for _ in range(max_iter):
        current = chain.fk(q)
        e_p = sub(position(goal), position(current))
        e_r = orientation_error(current, goal)
        if norm(e_p) < 2e-6 and norm(e_r) < 2e-5:
            return q
        error = e_p + [x*length_scale for x in e_r]
        j = [[x*(1 if i < 3 else length_scale) for x in row]
             for i, row in enumerate(chain.jacobian(q))]
        jt = list(zip(*j))
        a = mul(jt, j)
        for i in range(len(q)):
            a[i][i] += damping*damping
        step = solve_linear(a, [dot(row, error) for row in jt])
        scale = min(1., .15/max(norm(step), 1e-12))
        q = [max(joint.lower, min(joint.upper, v+scale*d))
             for joint, v, d in zip(chain.joints, q, step, strict=True)]
    raise ValueError("IK did not converge within limits/iteration budget")


def smooth(u):
    return u**3*(10+u*(-15+6*u))


def ptp(a, b, count):
    if count < 2:
        raise ValueError("Need at least two samples")
    return [[x+(y-x)*smooth(i/(count-1)) for x, y in zip(a, b, strict=True)]
            for i in range(count)]


def cartesian(chain, targets, seed):
    poses = []
    for target in targets:
        seed = ik(chain, target, seed)
        poses.append(seed)
    return poses


def translated_pose(t, p):
    out = [list(row) for row in t]
    for i in range(3):
        out[i][3] = p[i]
    return out


def workspace(chain, count=2500, seed=2400):
    rng = random.Random(seed)
    return [position(chain.fk([rng.uniform(j.lower, j.upper) for j in chain.joints]))
            for _ in range(count)]


def validate_motion(chain, poses, dt):
    if dt <= 0 or not poses or not all(chain.valid(q) for q in poses):
        raise ValueError("Invalid sample time or joint limits")
    for a, b in pairwise(poses):
        if any(abs(x-y)/dt > j.velocity+1e-8 for x, y, j in zip(a, b, chain.joints, strict=True)):
            raise ValueError("Joint velocity exceeded")


def planar_fk(q1, q2, l1=1., l2=.7):
    return l1*math.cos(q1)+l2*math.cos(q1+q2), l1*math.sin(q1)+l2*math.sin(q1+q2)


def planar_ik(x, y, l1=1., l2=.7):
    c = (x*x+y*y-l1*l1-l2*l2)/(2*l1*l2)
    if abs(c) > 1+1e-12:
        return []
    a = math.acos(max(-1., min(1., c)))
    return [(math.atan2(y, x)-math.atan2(l2*math.sin(q), l1+l2*math.cos(q)), q)
            for q in (a, -a)]


def validate_keyframes(chain, poses, times, context="motion"):
    """Validate joint limits and actual GLB SLERP segment speeds (radians/second).

    Each adjacent sample must move by less than pi: otherwise quaternion
    shortest-arc interpolation would not reproduce the specified joint motion.
    """
    if len(poses) != len(times) or len(times) < 2:
        raise ValueError(f"{context}: keyframe count mismatch")
    if not all(math.isfinite(t) for t in times) or times[0] != 0:
        raise ValueError(f"{context}: invalid keyframe times")
    if not all(chain.valid(q) for q in poses):
        raise ValueError(f"{context}: joint limits exceeded")
    for frame, ((a, b), (ta, tb)) in enumerate(
        zip(pairwise(poses), pairwise(times), strict=True), start=1
    ):
        dt = tb-ta
        if dt <= 0:
            raise ValueError(f"{context}: non-increasing keyframe times")
        for x, y, j in zip(a, b, chain.joints, strict=True):
            delta = abs(x-y)
            if delta >= math.pi:
                raise ValueError(f"{context}: {j.name} keyframe rotation >= pi")
            speed = delta/dt
            if speed > j.velocity+1e-8:
                raise ValueError(
                    f"{context}: {j.name} at keyframe {frame}: "
                    f"{speed:.4f} rad/s > {j.velocity:.4f} rad/s "
                    f"({speed/j.velocity:.1%}); increase scene duration"
                )
