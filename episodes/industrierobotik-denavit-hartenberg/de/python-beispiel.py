"""Executable teaching example; run via uv run --locked python from repo root."""
import math
from pathlib import Path

from owli_pipeline.robotics import dh_fk, load_irb, planar_fk
from owli_pipeline.transforms import compose, dh_matrix, transform_vector


def main():
    q1, q2 = math.radians(30), math.radians(60)
    t = compose(dh_matrix(q1, 0, 1, 0), dh_matrix(q2, 0, .7, 0))
    print("2R T_02:", t)
    print("2R TCP:", transform_vector(t, [0, 0, 0]))
    print("2R analytic:", planar_fk(q1, q2))
    root = Path(__file__).resolve().parents[3]
    chain = load_irb(root / "assets/models/abb-irb2400/abb-irb2400.urdf", .12)
    for q in ([0.]*6, [math.pi/2, 0, 0, 0, 0, 0], [.25, -.25, .48, .2, .65, -.3]):
        dh, urdf = dh_fk(q, .12), chain.fk(q)
        residual = max(abs(a-b) for x, y in zip(dh, urdf, strict=True)
                       for a, b in zip(x, y, strict=True))
        print("q [rad]:", q)
        print("DH:", dh)
        print("URDF:", urdf)
        print("Max. element residual:", residual)


if __name__ == "__main__":
    main()
