"""Rigid transformations and classical DH; metres, radians, column vectors.

T_ab maps coordinates from frame b to frame a. No renderer dependencies.
"""
from __future__ import annotations

import math

from .robotics import dot, eye, mul, rotation, translation


def rigid_inverse(t):
    """Inverse of a validated SE(3) matrix, not a generic matrix inverse."""
    validate_rigid(t)
    out = eye()
    for i in range(3):
        for j in range(3):
            out[i][j] = t[j][i]
        out[i][3] = -dot(out[i][:3], [t[j][3] for j in range(3)])
    return out


def validate_rigid(t, tolerance=1e-9):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and nonnegative")
    if (len(t) != 4 or any(len(row) != 4 for row in t)
            or not all(math.isfinite(v) for row in t for v in row)):
        raise ValueError("Expected a finite 4x4 transformation")
    if any(abs(a-b) > tolerance for a, b in zip(t[3], [0, 0, 0, 1], strict=True)):
        raise ValueError("Invalid homogeneous row")
    r = [row[:3] for row in t[:3]]
    if any(abs(dot(a, b) - (i == j)) > tolerance
           for i, a in enumerate(r) for j, b in enumerate(r)):
        raise ValueError("Rotation is not orthogonal")
    a, b, c = r
    det = (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0])
           + a[2]*(b[0]*c[1]-b[1]*c[0]))
    if abs(det-1) > tolerance:
        raise ValueError("Rotation must have determinant +1")


def transform_vector(t, v, *, point=True):
    """Apply T to a point (w=1) or a free direction (w=0)."""
    if not isinstance(point, bool):
        raise ValueError("point must be Boolean")
    validate_rigid(t)
    if len(v) != 3 or not all(math.isfinite(x) for x in v):
        raise ValueError("Expected finite 3-vector")
    return [dot(row, [*v, int(point)]) for row in t[:3]]


def dh_factors(theta, d, a, alpha):
    """Four classical DH operations in frame construction order."""
    if not all(math.isfinite(x) for x in (theta, d, a, alpha)):
        raise ValueError("Nonfinite DH parameter")
    return [rotation([0, 0, 1], theta), translation([0, 0, d]),
            translation([a, 0, 0]), rotation([1, 0, 0], alpha)]


def compose(*factors):
    out = eye()
    for factor in factors:
        validate_rigid(factor)
        out = mul(out, factor)
    return out


def dh_matrix(theta, d, a, alpha):
    """Closed form of classical DH, independent of the factor multiplication."""
    if not all(math.isfinite(x) for x in (theta, d, a, alpha)):
        raise ValueError("Nonfinite DH parameter")
    c, s = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)
    return [[c, -s*ca, s*sa, a*c], [s, c*ca, -c*sa, a*s],
            [0., sa, ca, d], [0., 0., 0., 1.]]
