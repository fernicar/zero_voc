"""Verified Exact-Integer / Rational Combat Kernels (v14)."""

from __future__ import annotations

from fractions import Fraction
from typing import List, Sequence, Tuple


class Z3CubedHaarKernel:
    """27-action odd-order transitive group kernel on G = Z_3^3 (Q-rank 26)."""

    ACTIONS: Tuple[Tuple[int, int, int], ...] = tuple(
        (w, s, m) for w in range(3) for s in range(3) for m in range(3)
    )

    @staticmethod
    def _sgn3(a: int) -> int:
        r = a % 3
        return 0 if r == 0 else (1 if r == 1 else -1)

    @classmethod
    def resolve(cls, x: Tuple[int, int, int], y: Tuple[int, int, int]) -> Tuple[int, int, int]:
        dw, ds, dm = (x[0] - y[0]) % 3, (x[1] - y[1]) % 3, (x[2] - y[2]) % 3
        sw, ss, sm = cls._sgn3(dw), cls._sgn3(ds), cls._sgn3(dm)
        k = (6 + 2 * (ds != 0)) * sw + (4 + 2 * (dm != 0)) * ss + (2 + 1 * (dw != 0)) * sm + 2 * sw * ss * sm
        b = 2 + 2 * (dw != 0) + (ds != 0) + (dm != 0)
        return k, b + max(0, k), b + max(0, -k)

    @classmethod
    def payoff_matrices(cls) -> Tuple[List[List[int]], List[List[int]]]:
        A = [[cls.resolve(x, y)[1] for y in cls.ACTIONS] for x in cls.ACTIONS]
        B = [[cls.resolve(x, y)[2] for y in cls.ACTIONS] for x in cls.ACTIONS]
        return A, B

    @classmethod
    def coset(cls, c: int) -> List[Tuple[int, int, int]]:
        c_mod = c % 3
        return [a for a in cls.ACTIONS if (a[0] + a[1] + a[2]) % 3 == c_mod]

    @classmethod
    def coset_ev(cls, c_att: int, c_def: int) -> Fraction:
        a_set, d_set = cls.coset(c_att), cls.coset(c_def)
        return Fraction(sum(cls.resolve(x, y)[0] for x in a_set for y in d_set), len(a_set) * len(d_set))


class IntegerSlider3DKernel:
    """3-line pure-integer 120-degree polynomial kernel on {0, ..., M}^3."""

    def __init__(self, scale_m: int = 10) -> None:
        if scale_m <= 0:
            raise ValueError("scale_m must be positive")
        self.m = int(scale_m)

    def resolve(self, v1: Tuple[int, int, int], v2: Tuple[int, int, int]) -> Fraction:
        a1, b1, c1 = v1
        a2, b2, c2 = v2
        m = self.m
        c_term = (a1 * b2 - b1 * a2) + (b1 * c2 - c1 * b2) + (c1 * a2 - a1 * c2)
        d_term = 3 * (a1 * a2 + b1 * b2 + c1 * c2) - (a1 + b1 + c1) * (a2 + b2 + c2)
        return Fraction(c_term * (2 * m * m - d_term), 3 * (m ** 4))

    def resolve_n_player(self, vectors: Sequence[Tuple[int, int, int]]) -> List[Fraction]:
        n = len(vectors)
        if n < 2:
            return [Fraction(0, 1)] * n
        return [
            sum((self.resolve(vi, vj) for j, vj in enumerate(vectors) if j != i), Fraction(0, 1)) / (n - 1)
            for i, vi in enumerate(vectors)
        ]


class SiphonMinKernel:
    """Exact rational min-capped exposure kernel on {0, ..., M}^3."""

    def __init__(self, scale_m: int = 10) -> None:
        if scale_m <= 0:
            raise ValueError("scale_m must be positive")
        self.m = int(scale_m)

    def resolve(self, v1: Tuple[int, int, int], v2: Tuple[int, int, int]) -> Fraction:
        a1, b1, c1 = v1
        a2, b2, c2 = v2
        s12 = min(a1, b2) + min(b1, c2) + min(c1, a2)
        s21 = min(a2, b1) + min(b2, c1) + min(c2, a1)
        return Fraction(s12 - s21, self.m)

    def resolve_triple_siphon(
        self, v1: Tuple[int, int, int], v2: Tuple[int, int, int], v3: Tuple[int, int, int]
    ) -> Tuple[Fraction, Fraction, Fraction]:
        def g(x: Tuple[int, int, int], y: Tuple[int, int, int], z: Tuple[int, int, int]) -> int:
            return min(x[0], y[1], z[1]) + min(x[1], y[2], z[2]) + min(x[2], y[0], z[0])

        g1, g2, g3 = g(v1, v2, v3), g(v2, v1, v3), g(v3, v1, v2)
        m = self.m
        return (
            Fraction(2 * g1 - g2 - g3, 2 * m),
            Fraction(2 * g2 - g1 - g3, 2 * m),
            Fraction(2 * g3 - g1 - g2, 2 * m),
        )


class Asymmetric3SCirculation:
    """Exact-integer 3x4x5 doubly-zero-sum blocks + K=60 Kirchhoff circulation."""

    M12 = ((0, -3, -2, 5), (-1, 0, 4, -3), (1, 3, -2, -2))
    M23 = ((-2, 2, -2, -3, 5), (-1, 1, -2, 4, -2), (1, -1, 3, 0, -3), (2, -2, 1, -1, 0))
    M31 = ((-3, -2, 5), (-1, 4, -3), (4, -2, -2), (-3, 1, 2), (3, -1, -2))
    SHIFTS = (5, 3, 4)
    EDGE_WEIGHTS = (12, 20, 15)

    @classmethod
    def resolve_3player_weighted(cls, i_smash: int, j_slice: int, k_spike: int) -> Tuple[int, int, int]:
        s12 = cls.M12[i_smash][j_slice] + cls.SHIFTS[0]
        s23 = cls.M23[j_slice][k_spike] + cls.SHIFTS[1]
        s31 = cls.M31[k_spike][i_smash] + cls.SHIFTS[2]
        w12, w23, w31 = cls.EDGE_WEIGHTS
        return (w12 * s12 - w31 * s31, w23 * s23 - w12 * s12, w31 * s31 - w23 * s23)
