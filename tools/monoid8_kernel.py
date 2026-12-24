#!/usr/bin/env python3
"""Scale-Free 120-Deg Exact-Rational Kernel (P_sf) & 8-Scalar O(N) Monoid.

INTENTIONALITY:
  Resolve arbitrary N-player continuous/discrete [0,1]^3 worlds (and beyond:
  <0 broken defects, >1 hyperbolic diminishing returns) in O(N) time instead
  of O(N^2) pairwise loops, while proving exact VoC=0 over the entire healthy
  orthant [0, inf)^3 in one line: uniform fields collapse to (N, 0,0,0,0,0,0,0).

THEORY & GUARDRAILS:
  * Scale-free sum-of-squares kernel P_sf(u1,u2) = (1/6) C(u1,u2) * S(u1,u2),
    zero sign-flip bugs past 1.0 (S >= 0 everywhere).
  * 3-regime transfer phi(x): <0 -> 0 (plus defect penalty delta <= 0),
    0..1 -> x, >1 -> 1 + L(x-1)/(L + x - 1) (strictly concave iff 0 < L < 3/2).
  * Pure additive commutative monoid Phi: Q^3 -> (Q^8, +, 0) (Rule 2 & 4 safe:
    zero floats, zero sqrt/trig, zero subtraction inside monoid fold).
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import sys
from typing import Sequence, Tuple

Vec3 = Tuple[Fraction, Fraction, Fraction]
Monoid8 = Tuple[Fraction, Fraction, Fraction, Fraction, Fraction, Fraction, Fraction, Fraction]
ZERO_MONOID8: Monoid8 = (Fraction(0),) * 8


def parse_vec3(spec: str) -> Vec3:
    parts = [Fraction(p.strip()) for p in spec.split(",")]
    if len(parts) != 3:
        raise ValueError(f"Expected 3 comma-separated rationals, got {spec!r}")
    return (parts[0], parts[1], parts[2])


def phi_rat(x: Fraction, headroom: Fraction = Fraction(1, 3)) -> Fraction:
    if x <= 0:
        return Fraction(0)
    if x <= 1:
        return x
    return 1 + (headroom * (x - 1)) / (headroom + (x - 1))


def defect_rat(v: Vec3) -> Fraction:
    return sum((min(Fraction(0), z) for z in v), Fraction(0))


def pairwise_u(v1: Vec3, v2: Vec3, headroom: Fraction = Fraction(1, 3)) -> Fraction:
    a1, b1, c1 = (phi_rat(z, headroom) for z in v1)
    a2, b2, c2 = (phi_rat(z, headroom) for z in v2)
    C = (a1 * b2 - b1 * a2) + (b1 * c2 - c1 * b2) + (c1 * a2 - a1 * c2)
    da, db, dc = a1 - a2, b1 - b2, c1 - c2
    S = (da - db) ** 2 + (db - dc) ** 2 + (dc - da) ** 2
    return (C * S) / 6 + defect_rat(v1) - defect_rat(v2)


def embed_monoid(v: Vec3, headroom: Fraction = Fraction(1, 3)) -> Monoid8:
    a, b, c = (phi_rat(z, headroom) for z in v)
    x = 2 * a - b - c
    y = b - c
    rsq = x * x + 3 * y * y
    return (Fraction(1), defect_rat(v), x, y, x * x - 3 * y * y, 2 * x * y, rsq * x, rsq * y)


def merge_monoid(m1: Monoid8, m2: Monoid8) -> Monoid8:
    return tuple(m1[k] + m2[k] for k in range(8))  # type: ignore[return-value]


def fold_monoid(vectors: Sequence[Vec3], headroom: Fraction = Fraction(1, 3)) -> Monoid8:
    acc = ZERO_MONOID8
    for v in vectors:
        acc = merge_monoid(acc, embed_monoid(v, headroom))
    return acc


def eval_from_monoid(v: Vec3, world: Monoid8, headroom: Fraction = Fraction(1, 3)) -> Fraction:
    n_tot, d_tot, m1, m2, m3, m4, m5, m6 = world
    a, b, c = (phi_rat(z, headroom) for z in v)
    x = 2 * a - b - c
    y = b - c
    rsq = x * x + 3 * y * y
    combat = (
        rsq * (x * m2 - y * m1)
        + (x * m6 - y * m5)
        + 2 * x * y * m3
        + (3 * y * y - x * x) * m4
    ) / 24
    return combat + (n_tot * defect_rat(v) - d_tot)


def _self_test() -> None:
    vecs: Sequence[Vec3] = [
        (Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(-1, 2), Fraction(2, 3), Fraction(5, 4)),
        (Fraction(3, 2), Fraction(3, 2), Fraction(1, 5)),
        (Fraction(0), Fraction(0), Fraction(0)),
        (Fraction(1, 3), Fraction(4, 5), Fraction(-1, 4)),
    ]
    w = fold_monoid(vecs)
    pays = []
    for vi in vecs:
        exact_pair = sum((pairwise_u(vi, vj) for vj in vecs), Fraction(0))
        fast = eval_from_monoid(vi, w)
        assert exact_pair == fast
        pays.append(fast)
    assert sum(pays, Fraction(0)) == 0

    grid = [(Fraction(a, 2), Fraction(b, 2), Fraction(c, 2)) for a in range(3) for b in range(3) for c in range(3)]
    wg = fold_monoid(grid)
    assert wg == (Fraction(27),) + (Fraction(0),) * 7
    assert eval_from_monoid((Fraction(5), Fraction(1, 7), Fraction(2, 3)), wg) == 0
    assert eval_from_monoid((Fraction(-1, 2), Fraction(1), Fraction(0)), wg) == Fraction(-27, 2)
    print("[PASS] tools/monoid8_kernel.py self-test OK (O(N) monoid == O(N^2) exact, grid VoC=0).")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/monoid8_kernel.py --self-test\n"
            "  python tools/monoid8_kernel.py --eval 1,0,0 0,1,0 0,0,1 3/2,0,0\n"
            "  python tools/monoid8_kernel.py --headroom 1/3 --eval -1/2,1,0 0,0,0 1,1,0"
        ),
    )
    ap.add_argument("--self-test", action="store_true", help="Verify O(N) monoid identity and grid VoC=0.")
    ap.add_argument("--headroom", type=Fraction, default=Fraction(1, 3), help="Asymptote headroom L in (0, 3/2).")
    ap.add_argument("--eval", nargs="+", metavar="a,b,c", help="Evaluate N rational 3D vectors via 8-scalar monoid.")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return
    if args.eval:
        vecs = [parse_vec3(s) for s in args.eval]
        world = fold_monoid(vecs, args.headroom)
        print(f"Monoid8 (N={world[0]}, D_def={world[1]}): {world[2:]}")
        for idx, v in enumerate(vecs):
            u = eval_from_monoid(v, world, args.headroom)
            print(f"  P{idx} {tuple(str(z) for z in v)} => net={u} (avg={u / len(vecs)})")
        return
    ap.print_help()


if __name__ == "__main__":
    main()
