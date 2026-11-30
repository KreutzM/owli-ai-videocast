import math
import random
from pathlib import Path

import pytest
from owli_pipeline.robotics import (
    dh_fk,
    ik,
    load_irb,
    norm,
    orientation_error,
    planar_fk,
    planar_ik,
    position,
    ptp,
    sub,
    translated_pose,
    validate_motion,
    workspace,
)

MODEL = Path(__file__).resolve().parents[1] / "assets/models/abb-irb2400/abb-irb2400.urdf"


@pytest.fixture
def chain():
    return load_irb(MODEL, .12)


def test_dh_matches_urdf(chain):
    rng = random.Random(42)
    for _ in range(50):
        q = [rng.uniform(j.lower, j.upper) for j in chain.joints]
        a, b = chain.fk(q), dh_fk(q, .12)
        for actual, expected in zip(a, b, strict=True):
            assert actual == pytest.approx(expected, abs=1e-8)


def test_zero_pose(chain):
    assert position(chain.fk([0]*6)) == pytest.approx([1.06, 0, 1.455], abs=1e-8)


def test_jacobian_finite_difference(chain):
    q = [.25, -.25, .48, .2, .65, -.3]
    actual = chain.fk(q)
    j = chain.jacobian(q)
    for i in range(6):
        perturbed = q.copy()
        perturbed[i] += 1e-6
        b = chain.fk(perturbed)
        numerical = sub(position(b), position(actual)) + orientation_error(actual, b)
        assert [x/1e-6 for x in numerical] == pytest.approx([row[i] for row in j], abs=2e-6)


def test_ik_roundtrip_and_failure(chain):
    q = [.25, -.25, .48, .2, .65, -.3]
    goal = chain.fk(q)
    result = ik(chain, goal, [x+.02 for x in q])
    actual = chain.fk(result)
    assert norm(sub(position(actual), position(goal))) < 2e-6
    assert norm(orientation_error(actual, goal)) < 2e-5
    with pytest.raises(ValueError):
        ik(chain, translated_pose(goal, [10, 0, 0]), q, max_iter=10)


def test_wrist_singularity(chain):
    q = [.25, -.25, .48, .2, 0, -.3]
    j = chain.jacobian(q)
    assert [row[3] for row in j] == pytest.approx([row[5] for row in j], abs=1e-8)


def test_planar_two_solutions():
    solutions = planar_ik(1.1, .55)
    assert len(solutions) == 2
    for q in solutions:
        assert planar_fk(*q) == pytest.approx((1.1, .55))
    assert planar_ik(3, 0) == []
    assert math.sin(planar_ik(1.7, 0)[0][1]) == pytest.approx(0, abs=1e-7)


def test_workspace_and_limits(chain):
    assert workspace(chain, 10) == workspace(chain, 10)
    q = [.25, -.25, .48, .2, .65, -.3]
    validate_motion(chain, ptp(q, [x+.1 for x in q], 100), 1/30)
    with pytest.raises(ValueError):
        validate_motion(chain, [q, [100]*6], 1/30)
