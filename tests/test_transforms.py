import math
import random

import pytest
from owli_pipeline.robotics import eye, planar_fk, rotation, translation
from owli_pipeline.transforms import (
    compose,
    dh_factors,
    dh_matrix,
    rigid_inverse,
    transform_vector,
    validate_rigid,
)


def close_matrix(a, b):
    for row, expected in zip(a, b, strict=True):
        assert row == pytest.approx(expected, abs=1e-10)


def test_point_direction_and_inverse():
    t = compose(translation([1, 0, 0]), rotation([0, 0, 1], math.pi/2))
    assert transform_vector(t, [1, 0, 0]) == pytest.approx([1, 1, 0])
    assert transform_vector(t, [1, 0, 0], point=False) == pytest.approx([0, 1, 0])
    assert transform_vector(rigid_inverse(t), [1, 1, 0]) == pytest.approx([1, 0, 0])
    close_matrix(compose(t, rigid_inverse(t)), eye())


def test_noncommuting_transforms():
    r, t = rotation([0, 0, 1], math.pi/2), translation([1, 0, 0])
    assert transform_vector(compose(r, t), [0, 0, 0]) == pytest.approx([0, 1, 0])
    assert transform_vector(compose(t, r), [0, 0, 0]) == pytest.approx([1, 0, 0])


def test_classical_dh_closed_form():
    rng = random.Random(44)
    for _ in range(80):
        q = [rng.uniform(-math.pi, math.pi) for _ in range(4)]
        t = dh_matrix(*q)
        validate_rigid(t)
        close_matrix(t, compose(*dh_factors(*q)))
        close_matrix(compose(t, rigid_inverse(t)), eye())


def test_planar_example():
    q1, q2 = math.radians(30), math.radians(60)
    t = compose(dh_matrix(q1, 0, 1, 0), dh_matrix(q2, 0, .7, 0))
    assert transform_vector(t, [0, 0, 0]) == pytest.approx([*planar_fk(q1, q2), 0])
    assert transform_vector(t, [0, 0, 0]) == pytest.approx([math.sqrt(3)/2, 1.2, 0])


@pytest.mark.parametrize("bad", [
    [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
    [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
    [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 1, 1]],
    [[float("nan"), 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
])
def test_reject_invalid_rigid_transform(bad):
    with pytest.raises(ValueError):
        rigid_inverse(bad)


@pytest.mark.parametrize("tolerance", [float("nan"), float("inf"), -1.0])
def test_invalid_tolerance(tolerance):
    with pytest.raises(ValueError, match="Tolerance"):
        validate_rigid(eye(), tolerance)


@pytest.mark.parametrize("point", [2, 1, 0, None])
def test_invalid_point_flag(point):
    with pytest.raises(ValueError, match="Boolean"):
        transform_vector(translation([1, 0, 0]), [0, 0, 0], point=point)
