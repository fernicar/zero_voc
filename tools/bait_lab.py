#!/usr/bin/env python3
"""Exact-Rational Bait Metrics, Cycle-Space Brushes & 7x5 Personality Diagnostic.

INTENTIONALITY:
  Quantify and synthesize "analyst bait" inside strict VoC=0 payoff matrices
  without floating-point drift or abs() sign erasure. Turns informal intuition
  about deceptive tables into deterministic Z/Q invariants (minimal zero-sum
  irreducibility, zero/mirror leakage, latent stake, signed Bias/Span, exact
  4-moment Kurtosis) and exports ready-to-audit TSVs.

THEORY & GUARDRAILS:
  * Signed zero-abs() coordinates from (S, M+, M-): d+ = S - M+, d- = S + M-,
    Latent Stake = min(d+, d-), Span = M+ - M-, Bias = M+ + M- (2*Midrange).
  * Cycle-space brushes: 2x2 Ryser switches span all (m-1)(n-1) doubly-zero-sum
    m x n perturbations; 3x3 RPS cycles span all C(n-1, 2) skew perturbations.
  * Includes the verified 7x5 Zero-EV Personality Diagnostic Matrix (Q-rank 4/4)
    and the all-8 ORBIT_INVARIANT cube-flip table (K + K_{T_b}).
  * Pure Python stdlib (int/Fraction), float=0.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import pathlib
import sys
from typing import Dict, List, Sequence, Tuple

PERSONALITY_7X5: List[Tuple[str, List[int]]] = [
    ("Steamroller",  [ 2,  4,  1,  3, -10]),
    ("Lottery",      [-4, -1, -3, -2,  10]),
    ("Sniper",       [ 9, -9,  0,  0,   0]),
    ("High_Roller",  [-4,  7,  6, -5,  -4]),
    ("Analyst_Bait", [-2, -2, -2,  3,   3]),
    ("Safe_Anchor",  [-1,  1, -2,  1,   1]),
    ("Abstainer",    [ 0,  0,  0,  0,   0]),
]

CUBE_FLIP_NAMES = ["None", "R", "R_S", "S", "S_P", "P", "P_R", "All3"]
CUBE_FLIP_8X8: List[List[int]] = [
    [ 0, -1, -3,  0,  3,  1,  0,  0],
    [ 1,  0,  0,  3,  0,  0, -1, -3],
    [ 3,  0,  0,  1,  0,  0, -3, -1],
    [ 0, -3, -1,  0,  1,  3,  0,  0],
    [-3,  0,  0, -1,  0,  0,  3,  1],
    [-1,  0,  0, -3,  0,  0,  1,  3],
    [ 0,  1,  3,  0, -3, -1,  0,  0],
    [ 0,  3,  1,  0, -1, -3,  0,  0],
]


def exact_rank(mat: Sequence[Sequence[Fraction]]) -> int:
    A = [[Fraction(x) for x in r] for r in mat]
    if not A or not A[0]:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, m) if A[i][c] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = Fraction(1, A[r][c])
        A[r] = [x * inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][k] - f * A[r][k] for k in range(n)]
        r += 1
    return r


def is_minimal_zero_sum(vec: Sequence[Fraction]) -> bool:
    """True iff sum(vec)==0, no zero entries, and no non-empty proper subset sums to 0."""
    n = len(vec)
    if n == 0 or sum(vec, Fraction(0)) != 0 or any(x == 0 for x in vec):
        return False
    # Exact DP over subset sums (safe for tabletop sizes n <= 20)
    reachable = {Fraction(0)}
    for idx, x in enumerate(vec):
        nxt = set(reachable)
        for s in reachable:
            ns = s + x
            if ns == 0 and idx < n - 1:
                return False
            nxt.add(ns)
        reachable = nxt
    # Verify no proper subset of size 1..n-1 sums to 0 via bitmask for n <= 16
    if n <= 16:
        for mask in range(1, (1 << n) - 1):
            acc = Fraction(0)
            for i in range(n):
                if (mask >> i) & 1:
                    acc += vec[i]
            if acc == 0:
                return False
    return True


def audit_row(vec: Sequence[Fraction]) -> Dict[str, object]:
    n = len(vec)
    S = sum((x for x in vec if x > 0), Fraction(0))
    M_pos, M_neg = max(vec), min(vec)
    dp, dm = S - M_pos, S + M_neg
    zeros = sum(1 for x in vec if x == 0)
    mirrors = sum(
        1 for i in range(n) for j in range(i + 1, n)
        if vec[i] != 0 and vec[i] + vec[j] == 0
    )
    mu = sum(vec, Fraction(0)) / n
    mu2 = sum(((x - mu) ** 2 for x in vec), Fraction(0)) / n
    mu3 = sum(((x - mu) ** 3 for x in vec), Fraction(0)) / n
    mu4 = sum(((x - mu) ** 4 for x in vec), Fraction(0)) / n
    kurt = (mu4 / (mu2 * mu2)) if mu2 != 0 else Fraction(0)
    return {
        "sum": sum(vec, Fraction(0)),
        "S": S,
        "d_pos": dp,
        "d_neg": dm,
        "latent": min(dp, dm),
        "span": M_pos - M_neg,
        "bias": M_pos + M_neg,
        "zeros": zeros,
        "mirrors": mirrors,
        "minimal": is_minimal_zero_sum(vec),
        "mu2": mu2,
        "mu3": mu3,
        "kurt": kurt,
    }


def apply_ryser_brush(
    mat: List[List[Fraction]], r1: int, r2: int, c1: int, c2: int, delta: Fraction
) -> List[List[Fraction]]:
    """Apply an exact 2x2 Ryser switch preserving all row and column sums."""
    out = [list(row) for row in mat]
    out[r1][c1] += delta
    out[r1][c2] -= delta
    out[r2][c1] -= delta
    out[r2][c2] += delta
    return out


def apply_rps_brush(
    mat: List[List[Fraction]], i: int, j: int, k: int, delta: Fraction
) -> List[List[Fraction]]:
    """Apply an exact 3-cycle RPS brush preserving skew-symmetry and VoC=0."""
    out = [list(row) for row in mat]
    for a, b in ((i, j), (j, k), (k, i)):
        out[a][b] += delta
        out[b][a] -= delta
    return out


def emit_personality_tsv() -> str:
    lines = ["' tier: J_PersonalityDiagnostic_7x5 (exact Q-rank=4, VoC=0 both PoVs)"]
    idx = 0
    for rname, row in PERSONALITY_7X5:
        for c_idx, val in enumerate(row, 1):
            idx += 1
            cname = f"C{c_idx}"
            lines.append(f"{val}\t[]\tthinker:person\toption:{rname}\tvs:{cname}\tinteraction:t{idx}")
            lines.append(f"{-val}\t[]\tthinker:CPU\toption:{cname}\tvs:{rname}\tinteraction:t{idx}")
    return "\n".join(lines) + "\n"


def emit_cubeflip_tsv() -> str:
    lines = ["' tier: J_CubeFlip8 (K + K_{T_b}, all-8 ORBIT_INVARIANT, Q-rank=4)"]
    idx = 0
    for i, rname in enumerate(CUBE_FLIP_NAMES):
        for j, cname in enumerate(CUBE_FLIP_NAMES):
            idx += 1
            v = CUBE_FLIP_8X8[i][j]
            lines.append(f"{v}\t[]\tthinker:P1\toption:{rname}\tvs:{cname}\tinteraction:t{idx}")
            lines.append(f"{-v}\t[]\tthinker:P2\toption:{cname}\tvs:{rname}\tinteraction:t{idx}")
    return "\n".join(lines) + "\n"


def _print_audit(title: str, rows: Sequence[Tuple[str, Sequence[int]]]) -> None:
    mat = [[Fraction(x) for x in r] for _, r in rows]
    rk = exact_rank(mat)
    max_rk = min(len(mat), len(mat[0])) - 1
    print(f"=== {title} ({len(mat)}x{len(mat[0])} | Q-rank={rk}/{max_rk}) ===")
    for name, raw in rows:
        st = audit_row([Fraction(x) for x in raw])
        print(
            f"  {name:14s} | S={str(st['S']):2s} lat={str(st['latent']):2s} "
            f"Span={str(st['span']):2s} Bias={int(st['bias']):+3d} | "
            f"z={st['zeros']} mir={st['mirrors']} min={str(st['minimal']):5s} | "
            f"mu2={str(st['mu2']):6s} kurt={str(st['kurt'])}"
        )


def _self_test() -> None:
    pmat = [[Fraction(x) for x in r] for _, r in PERSONALITY_7X5]
    assert exact_rank(pmat) == 4
    assert all(sum(r) == 0 for r in pmat)
    assert all(sum(pmat[i][j] for i in range(7)) == 0 for j in range(5))
    # Verify Analyst Bait is strictly minimal zero-sum with latent stake 3
    ab = audit_row(pmat[4])
    assert ab["minimal"] is True and ab["latent"] == 3 and ab["mirrors"] == 0

    # Verify Ryser brush preserves doubly-zero-sum
    bmat = apply_ryser_brush(pmat, 0, 1, 0, 1, Fraction(1))
    assert all(sum(r) == 0 for r in bmat)
    assert all(sum(bmat[i][j] for i in range(7)) == 0 for j in range(5))

    # Verify all-8 cube flip ORBIT_INVARIANT
    cmat = [[Fraction(x) for x in r] for r in CUBE_FLIP_8X8]
    assert exact_rank(cmat) == 4
    ref_sorted = sorted(cmat[0])
    assert all(sorted(r) == ref_sorted for r in cmat)
    # Verify RPS brush preserves skew-symmetry and zero row sums
    rmat = apply_rps_brush(cmat, 0, 1, 2, Fraction(2))
    assert all(sum(r) == 0 for r in rmat)
    assert all(rmat[i][j] == -rmat[j][i] for i in range(8) for j in range(8))
    print("[PASS] tools/bait_lab.py self-test OK (7x5, CubeFlip8, Ryser/RPS brushes verified).")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/bait_lab.py --self-test\n"
            "  python tools/bait_lab.py --audit-7x5\n"
            "  python tools/bait_lab.py --audit-cubeflip\n"
            "  python tools/bait_lab.py --emit-7x5 -o tsv/J_Personality7x5.tsv"
        ),
    )
    ap.add_argument("--self-test", action="store_true", help="Run exact verification suite.")
    ap.add_argument("--audit-7x5", action="store_true", help="Print exact Z/Q shape audit of 7x5 diagnostic.")
    ap.add_argument("--audit-cubeflip", action="store_true", help="Print exact Z/Q shape audit of all-8 CubeFlip.")
    ap.add_argument("--emit-7x5", action="store_true", help="Emit 7x5 Personality Diagnostic TSV.")
    ap.add_argument("--emit-cubeflip", action="store_true", help="Emit all-8 CubeFlip TSV.")
    ap.add_argument("-o", "--output", type=pathlib.Path, help="Optional output path for --emit-*.")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return
    if args.audit_7x5:
        _print_audit("7x5 Personality Diagnostic", PERSONALITY_7X5)
        return
    if args.audit_cubeflip:
        _print_audit("All-8 ORBIT_INVARIANT CubeFlip", list(zip(CUBE_FLIP_NAMES, CUBE_FLIP_8X8)))
        return
    if args.emit_7x5 or args.emit_cubeflip:
        txt = emit_personality_tsv() if args.emit_7x5 else emit_cubeflip_tsv()
        if args.output:
            args.output.write_text(txt, encoding="utf-8")
            print(f"Wrote {args.output} ({len(txt.splitlines())} lines)")
        else:
            sys.stdout.write(txt)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
