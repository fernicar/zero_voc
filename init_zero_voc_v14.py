"""Initializer for the zero-voc (v14) repository.

Creates zero-voc/ and zero_voc_v14.zip (pure Python stdlib, zero external deps)
and executes the exhaustive exact-rational unit test suite.
"""

from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

README_MD = r'''# zero-voc (v14)

**Exact-Rational Verification of Zero Value of Computation ($\text{VoC} = 0$) & Equalizing Decision Spaces.**

Pure Python standard library (`int` and `fractions.Fraction` only — zero IEEE 754 floats in the kernel, zero third-party dependencies).

## Quickstart
```bash
python -m unittest -v test_v14.py
```

## Contents
- `SPEC_v14.md` — Two-part thesis (`[THEOREM]` vs `[BOLD CONJECTURE]` vs `[OPEN GAPS]`), open-world defeasible certification, and randomizer/adversary contracts.
- `SPARRING_DIFF.md` — Dual-model diff log (Rows 1–10) recording verified guardrails and upgrades.
- `stream_v14.py` — `ConsequenceStream` (`<<`), exact-rational `StatCell` streaming monoids ($O(\text{unique states})$ RAM), order-independent TSV ingestion, and unified Rank-$k$ roll-up `measure(dim, collapse=...)`.
- `audit_v14.py` — Pure-`Fraction` orthogonal $\Sigma/\Delta$ bimatrix dissector (`exact_rank`, `exact_gram_charpoly`, `sign_topology`), supergame parent-wrapping defeasibility (`audit_supergame`), interaction-aligned net-diff dominance, unit-safe branch Petri-net incidence (Floyd iff out-degree $\le 1$, else DFS), and exact channel independence (`d6 = d2 × d3`).
- `kernels_v14.py` — Four verified pure-integer kernels (`Z3CubedHaarKernel` + 3-coset faction partition, 3-line `IntegerSlider3DKernel`, `SiphonMinKernel`, and `Asymmetric3SCirculation`).
- `test_v14.py` — Exhaustive exact-rational verification suite.
'''

SPEC_V14 = r'''# zero-voc (v14) — Exact-Rational Verification of Zero Value of Computation

## 0. Thesis & Epistemic Contracts

### Two-Part Thesis
- **[THEOREM — Provable inside the formal domain (Z / Q, Lean 4)]:**
  One can construct richly embellished, exact-rational (Z / Q) decision spaces
  (S, K, mu) in which every analytical tool in a specified distinguisher class D
  (expectation, variance, LP/minimax, exact DP under symmetric knockout rules,
  and self-play RL/MCTS) is provably nullified — yielding identically Zero Value
  of Computation (VoC = 0) — under explicit node-scope, randomizer-model, and
  group-invariance contracts.
- **[BOLD CONJECTURE — Testable in the actual world]:**
  Because real-world deliberation carries strictly positive metabolic/compute
  cost (c > 0), certifying VoC = 0 makes halting deliberation (HALT) strictly
  meta-optimal. Transparent, progressively obfuscated VoC = 0 sandboxes act as
  epistemic diagnostic & training instruments that surface hidden consequences
  into Common Knowledge (Aumann, 1976), distinguish stopping failures (illusion
  of control, apophenia, superstitious conditioning — Langer 1975; Skinner 1948)
  from normative optimal stopping (insight or functional boredom — Kurzban et al.
  2013; Schmidhuber 2010), and train transferable HALT habits against predatory
  zero-leverage systems.
- **[OPEN GAPS — Explicit Engineering To-Do Queue]:**
  1. Multi-pool `first-to-0` absorbing knockout theorem without `max`-norm cliffs.
  2. Stateful coupled ecological Markov game dynamics (cyclic pools + `(0,0,0)` decomposer).
  3. Lean 4 machine-checked proofs for core kernels + plain-language space-combat UI.

### Ownership, Non-Verbal Cognition, & Standing Dependencies
- **Provenance:** Authored and owned by the User with iterative AI sparring (`SPARRING_DIFF.md`). Every gap is tracked as an explicit engineering to-do item.
- **Tacit / Non-Verbal Gap (Polanyi / Anendophasia):** Formal code is a provisional projection of one observer's mental model; cross-referencing tacit intuition against label-invariant algebra surfaces blind spots in both.
- **Standing Dependency (Wigner):** Formal invariants hold inside the mathematical specification; correspondence to lived play remains an empirical standing dependency.

---

## 1. Core Architectural Laws (v14)
1. **Exact Arithmetic Discipline (Z / Q, Zero Dependencies):** All arithmetic uses exact Python `int` and `fractions.Fraction`. IEEE 754 floats, `.limit_denominator()` guessing, and transcendental approximations (`sin`/`cos`/`atan2`/`sqrt`) are prohibited in the kernel.
2. **Open-World Defeasible Certification (`provisional=True`):** Every certificate is strictly scoped to `(scope_node, seat, randomizer_contract, provisional=True)`. Local `ORBIT_INVARIANT` is *not* closed under parent-wrapping inside a larger meta-game (Outside Option / Participation Constraint; Variance Downgrade).
3. **Explicit Randomizer / Adversary Contracts:**
   - `HYPERGEOMETRIC_DIDACTIC`: Finite deck without replacement (exact short-run proportions; requires memoryless-observer / no card-counting contract).
   - `PRNG_BLACKBOX`: Deterministic seeded PRNG (requires non-state-predicting observer).
   - `IID_CSPRNG`: True i.i.d. or cryptographically secure RNG (immune to card-counting and seed recovery).
4. **Orthogonal Decomposition:** Any 2-party bimatrix `(A, B)` splits cleanly into Cooperative Drift `Sigma = (A + B) / 2` and Adversarial Core `Delta = A - B`, audited with permutation- and 90-degree-invariant exact fingerprints (`Q`-rank, nullity, sign-degree topology, sorted row multisets, exact `Q` Gram characteristic polynomial).
5. **Lazy Uncollapsed Streaming (`stream_v14.py`):** `ConsequenceStream` (`<<`) accumulates order-independent `StatCell` exact-rational sufficient-statistic monoids in `O(unique_states)` RAM, deferring collapse to pluggable functionals (`sum`, `mean`, `pmf`, custom evaluators) across any projection dimension `measure(dim, collapse=...)`.
6. **Unit-Safe Petri-Net & Aligned Dominance (`audit_v14.py`):** Multi-pool resource cycles are computed via thinker-isolated branch incidence (never diluting across incompatible units); Floyd's Tortoise & Hare runs iff `max out-degree <= 1` and escalates to DFS on branching graphs. Dominance graphs use interaction-aligned net differences (`outcome_A - outcome_B > 0`), immune to per-cell affine offsets.
'''

SPARRING_DIFF = r'''# SPARRING_DIFF.md — Dual-Model Diff Log (Piccolo <-> Goku)

Tracks exact divergences between the Human/Tacit model ("Piccolo") and the
Formal Algebraic/CS model ("Goku"). Load alongside `SPEC_v14.md` so new
sessions inherit all verified guardrails immediately.

| # | Direction | Topic | Divergence / Catch | Locked-In v14 Upgrade |
|---|---|---|---|---|
| 1 | **Piccolo -> Goku** | Continuous Nash existence | Piccolo challenged applying Nash (1950) to infinite sliders `[0,1]^3`. | Use direct deviation proof or Glicksberg (1952) for compact continuous games. |
| 2 | **Piccolo -> Goku** | `N_ThreeParties` `5/4` vs `2` pool flux | v12/v13 `pool_flow_graph()` mixed thinkers and diluted incompatible units (`HP + stamina + boss_HP`). | Thinker-isolated branch Petri-net incidence (`audit_v14.analyze_branch_pool_petri_net` -> exact `4, 4, 4`). Floyd iff `max out-degree <= 1`, else DFS. |
| 3 | **Piccolo -> Goku** | `I_DemonCrusade` hidden cycles | Raw `leaf > 0` got fooled by per-cell offsets (`+4 vs +7`, `-1 vs -4`). | Interaction-aligned net-difference dominance (`outcome_A - outcome_B > 0`) in `audit_v14.interaction_aligned_dominance()`. |
| 4 | **Piccolo -> Goku** | Lazy uncollapsed stream (`sum` vs `mean`) | Stream holds uncollapsed empirical measure; `sum` is just the first collapse evaluator. | Pluggable `collapse=` functionals on `ConsequenceStream.measure(dim, collapse=...)`; supports ragged list lengths (`3, 2, N`). |
| 5 | **Goku -> Piccolo** | Float-free 3-slider 120-deg kernel | RGB/trig (`atan2/sin/cos/sqrt`) violated exact Z/Q. | 3-line pure-integer polynomial `P = C*(2*M^2 - D)/(3*M^4)` in `kernels_v14.IntegerSlider3DKernel`. |
| 6 | **Goku -> Piccolo** | Zero-caveat Haar vs. Mean-only + 3-Cosets | First-moment parity leaks `55.6%-61.1%` to DP under `0-HP` knockouts. | `ORBIT_INVARIANT` vs `MEAN_EQUALIZING_ONLY` + `Z3CubedHaarKernel` (Q-rank 26, DP=0.5) + 3-coset hidden-cycle partition. |
| 7 | **Goku -> Piccolo** | Label-invariant algebraic X-ray | Visual "diagonals" and row order are obfuscation artifacts. | Orthogonal `Sigma/Delta` split + pure-Fraction `exact_rank`, `sign_topology`, `row_multisets`, and `exact_gram_charpoly` in `audit_v14.dissect_bimatrix()`. |
| 8 | **Goku -> Piccolo** | Streaming `measure(dim)` & `O(unique)` RAM | Raw `stringstream` leaf lists grow `O(T)` and depend on TSV column order. | Order-independent `frozenset` keys, event-ID stripping, associative exact-rational `StatCell` monoids, cardinality `auto_axes()`. |
| 9 | **Piccolo -> Goku** | Node-scoped provisionality & nested roots | Local `ORBIT_INVARIANT` is not closed under parent-wrapping (Outside Option & Variance Downgrade). | Node-scoped defeasible certificates (`provisional=True`) + `audit_v14.audit_supergame()`. |
| 10 | **Piccolo -> Goku** | Randomizer contracts & parallel channels | Identical TSVs can come from shuffle-bags, seeded PRNGs, or CSPRNGs; one `d6` can run independent `d2 x d3` channels. | Explicit `randomizer_contract` on every certificate + exact-rational `audit_v14.audit_channel_independence()`. |
'''

STREAM_V14 = r'''"""Exact-Rational Lazy Streaming Monoid & Rank-k OLAP Roll-up (v14)."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


class StatCell:
    """Exact-rational sufficient-statistic monoid cell (lossless over Z/Q)."""

    __slots__ = ("count", "total", "l1_total", "sq_total", "hist")

    def __init__(self) -> None:
        self.count: int = 0
        self.total: Fraction = Fraction(0, 1)
        self.l1_total: Fraction = Fraction(0, 1)
        self.sq_total: Fraction = Fraction(0, 1)
        self.hist: Counter = Counter()

    def add_value(self, val: Fraction, weight: int = 1) -> None:
        v = Fraction(val)
        self.count += weight
        self.total += v * weight
        self.l1_total += abs(v) * weight
        self.sq_total += (v * v) * weight
        self.hist[v] += weight

    def merge(self, other: "StatCell") -> "StatCell":
        out = StatCell()
        out.count = self.count + other.count
        out.total = self.total + other.total
        out.l1_total = self.l1_total + other.l1_total
        out.sq_total = self.sq_total + other.sq_total
        out.hist = self.hist + other.hist
        return out

    @property
    def mean(self) -> Fraction:
        return self.total / self.count if self.count else Fraction(0, 1)

    @property
    def l1_mean(self) -> Fraction:
        return self.l1_total / self.count if self.count else Fraction(0, 1)

    @property
    def variance(self) -> Fraction:
        if not self.count:
            return Fraction(0, 1)
        m = self.mean
        return self.sq_total / self.count - m * m

    @property
    def normalized_pmf(self) -> Tuple[Tuple[Fraction, Fraction], ...]:
        if not self.count:
            return ()
        return tuple(sorted((v, Fraction(c, self.count)) for v, c in self.hist.items()))

    def __repr__(self) -> str:
        return f"StatCell(mean={self.mean}, sum={self.total}, n={self.count}, var={self.variance})"


COLLAPSE_CELL: Callable[[StatCell], StatCell] = lambda c: c
COLLAPSE_SUM: Callable[[StatCell], Fraction] = lambda c: c.total
COLLAPSE_MEAN: Callable[[StatCell], Fraction] = lambda c: c.mean
COLLAPSE_PMF: Callable[[StatCell], Tuple[Tuple[Fraction, Fraction], ...]] = lambda c: c.normalized_pmf
COLLAPSE_MEAN_VAR: Callable[[StatCell], Tuple[Fraction, Fraction]] = lambda c: (c.mean, c.variance)


def _parse_exact_number(token: str) -> Optional[Fraction]:
    t = token.strip().strip('"').strip("'")
    if not t or t.lower() in ("none", "null"):
        return None
    if "/" in t:
        try:
            return Fraction(t)
        except (ValueError, ZeroDivisionError):
            return None
    try:
        return Fraction(int(t), 1)
    except ValueError:
        pass
    try:
        return Fraction(t)
    except ValueError:
        return None


def _apply_mod_queue(val: Fraction, mod_str: str) -> Fraction:
    s = mod_str.strip().strip('"').strip("'")
    if not (s.startswith("[") and s.endswith("]")):
        return val
    inner = s[1:-1].strip()
    if not inner:
        return val
    result = val
    for entry in (e.strip() for e in inner.replace(",", ";").split(";") if e.strip()):
        if ":" in entry:
            kind, amt_s = entry.split(":", 1)
            amt = _parse_exact_number(amt_s)
            if amt is not None:
                k = kind.strip()
                result = (result * amt) if k in ("scale", "count") else (result + amt)
    return result


class ConsequenceStream:
    """Lazy exact-rational OLAP monoid stream with stringstream ``<<`` ergonomics."""

    def __init__(
        self,
        scope: str = "local_node",
        randomizer_contract: str = "UNSPECIFIED",
        default_axes: Optional[Sequence[str]] = None,
        drop_event_ids: Sequence[str] = ("interaction", "tick", "timestamp"),
    ) -> None:
        self.scope = scope
        self.randomizer_contract = randomizer_contract
        self.meta: Dict[str, str] = {}
        self.cells: Dict[frozenset, StatCell] = {}
        self.default_axes: Optional[List[str]] = list(default_axes) if default_axes else None
        self.drop_event_ids = set(drop_event_ids)
        self.total_events: int = 0

    def __lshift__(self, line: str) -> "ConsequenceStream":
        stripped = line.strip().lstrip("\ufeff")
        if not stripped:
            return self
        if stripped.startswith("'"):
            content = stripped[1:].strip()
            if ":" in content:
                k, v = content.split(":", 1)
                self.meta[k.strip()] = v.strip()
            return self
        parts = [p.strip() for p in stripped.split("\t")]
        if not parts or parts[0].startswith("'"):
            return self
        val = _parse_exact_number(parts[0])
        if val is None:
            return self
        if len(parts) > 1 and parts[1]:
            val = _apply_mod_queue(val, parts[1])

        tags: Dict[str, str] = {}
        for cell in parts[2:]:
            if ":" in cell:
                k, v = cell.split(":", 1)
                key = k.strip().strip('"').strip("'")
                if key not in self.drop_event_ids:
                    tags[key] = v.strip().strip('"').strip("'")
        fkey = frozenset(tags.items())
        if fkey not in self.cells:
            self.cells[fkey] = StatCell()
        self.cells[fkey].add_value(val)
        self.total_events += 1
        return self

    @classmethod
    def from_tsv(
        cls,
        text: str,
        scope: str = "local_node",
        randomizer_contract: str = "UNSPECIFIED",
        default_axes: Optional[Sequence[str]] = None,
    ) -> "ConsequenceStream":
        stream = cls(scope=scope, randomizer_contract=randomizer_contract, default_axes=default_axes)
        for line in text.lstrip("\ufeff").splitlines():
            stream << line
        if "tier" in stream.meta and scope == "local_node":
            stream.scope = stream.meta["tier"]
        return stream

    def merge(self, other: "ConsequenceStream", scope: Optional[str] = None) -> "ConsequenceStream":
        out = ConsequenceStream(
            scope=scope or f"{self.scope}+{other.scope}",
            randomizer_contract=self.randomizer_contract if self.randomizer_contract == other.randomizer_contract else "MIXED",
        )
        out.meta = {**self.meta, **other.meta}
        for k, cell in self.cells.items():
            out.cells[k] = cell.merge(StatCell())
        for k, cell in other.cells.items():
            out.cells[k] = out.cells[k].merge(cell) if k in out.cells else cell.merge(StatCell())
        out.total_events = self.total_events + other.total_events
        return out

    def auto_axes(self) -> List[str]:
        if self.default_axes is not None:
            return list(self.default_axes)
        val_sets: Dict[str, set] = {}
        for fkey in self.cells:
            for k, v in fkey:
                val_sets.setdefault(k, set()).add(v)
        ranked = [(len(vs), k) for k, vs in val_sets.items() if len(vs) >= 2]
        ranked.sort()
        return [k for _, k in ranked]

    def measure(
        self,
        dim: int = 0,
        axes: Optional[Sequence[str]] = None,
        collapse: Callable[[StatCell], Any] = COLLAPSE_CELL,
        filter_tags: Optional[Dict[str, str]] = None,
    ) -> Any:
        chosen = (list(axes) if axes is not None else self.auto_axes())[:dim]

        def _matches(td: Dict[str, str]) -> bool:
            return True if not filter_tags else all(td.get(k) == v for k, v in filter_tags.items())

        if not chosen:
            agg = StatCell()
            for fkey, cell in self.cells.items():
                if _matches(dict(fkey)):
                    agg = agg.merge(cell)
            return collapse(agg)

        raw: Dict[str, Any] = {}
        for fkey, cell in self.cells.items():
            td = dict(fkey)
            if not _matches(td):
                continue
            path = [td.get(ax, "_") for ax in chosen]
            cur = raw
            for p in path[:-1]:
                cur = cur.setdefault(p, {})
            cur[path[-1]] = cur[path[-1]].merge(cell) if path[-1] in cur else cell.merge(StatCell())

        def _apply(node: Any) -> Any:
            if isinstance(node, StatCell):
                return collapse(node)
            return {k: _apply(v) for k, v in sorted(node.items())}

        return _apply(raw)

    def certify_branches(
        self,
        axis: Optional[str] = None,
        seat: Optional[str] = None,
        filter_tags: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        ft = dict(filter_tags or {})
        if seat is not None:
            ft["thinker"] = seat
        ax = axis or (self.auto_axes()[0] if self.auto_axes() else None)
        if ax is None:
            return {
                "scope": self.scope, "seat": seat, "provisional": True,
                "randomizer_contract": self.randomizer_contract,
                "grade": "DEGENERATE", "summary_cell": self.measure(0, filter_tags=ft),
            }

        vec: Dict[str, StatCell] = self.measure(dim=1, axes=[ax], collapse=COLLAPSE_CELL, filter_tags=ft)
        means = {k: c.mean for k, c in vec.items()}
        sums = {k: c.total for k, c in vec.items()}
        vars_ = {k: c.variance for k, c in vec.items()}
        pmfs = {k: c.normalized_pmf for k, c in vec.items()}
        counts = {k: c.count for k, c in vec.items()}

        if len(vec) <= 1:
            grade = "DEGENERATE"
        elif len(set(pmfs.values())) == 1:
            grade = "ORBIT_INVARIANT"
        elif len(set(means.values())) == 1:
            grade = "MEAN_EQUALIZING_ONLY"
        else:
            grade = "NON_EQUALIZING"

        return {
            "scope": self.scope,
            "seat": seat,
            "axis": ax,
            "provisional": True,
            "randomizer_contract": self.randomizer_contract,
            "grade": grade,
            "warning_dissect_deeper": grade in ("ORBIT_INVARIANT", "MEAN_EQUALIZING_ONLY"),
            "means": means,
            "sums": sums,
            "variances": vars_,
            "counts": counts,
            "summary_cell": self.measure(0, filter_tags=ft),
        }
'''

AUDIT_V14 = r'''"""Label-Invariant Exact-Rational Dissector & Structural Auditors (v14)."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple


def _to_frac_matrix(rows: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    return [[Fraction(x) for x in row] for row in rows]


def exact_rank(mat: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q via Gauss-Jordan elimination."""
    m = _to_frac_matrix(mat)
    if not m or not m[0]:
        return 0
    n_rows, n_cols = len(m), len(m[0])
    rank = 0
    for col in range(n_cols):
        pivot = next((r for r in range(rank, n_rows) if m[r][col] != 0), None)
        if pivot is None:
            continue
        m[rank], m[pivot] = m[pivot], m[rank]
        pv = m[rank][col]
        m[rank] = [v / pv for v in m[rank]]
        for r in range(n_rows):
            if r != rank and m[r][col] != 0:
                factor = m[r][col]
                m[r] = [m[r][c] - factor * m[rank][c] for c in range(n_cols)]
        rank += 1
        if rank == n_rows:
            break
    return rank


def exact_nullity(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    return len(mat[0]) - exact_rank(mat)


def _mat_mul(A: List[List[Fraction]], B: List[List[Fraction]]) -> List[List[Fraction]]:
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), Fraction(0, 1)) for j in range(m)] for i in range(n)]


def exact_gram_charpoly(mat: Sequence[Sequence[Any]]) -> Tuple[Fraction, ...]:
    """Exact characteristic polynomial of Gram(mat) over Q via Faddeev-LeVerrier."""
    M = _to_frac_matrix(mat)
    if not M or not M[0]:
        return (Fraction(1, 1),)
    n, m = len(M), len(M[0])
    MT = [[M[i][j] for i in range(n)] for j in range(m)]
    G = _mat_mul(MT, M) if m <= n else _mat_mul(M, MT)
    d = len(G)

    coeffs: List[Fraction] = [Fraction(1, 1)]
    Mk = [[Fraction(0, 1) for _ in range(d)] for _ in range(d)]
    for k in range(1, d + 1):
        GM_prev = _mat_mul(G, Mk)
        c_prev = coeffs[-1]
        Mk = [[GM_prev[i][j] + (c_prev if i == j else Fraction(0, 1)) for j in range(d)] for i in range(d)]
        GMk = _mat_mul(G, Mk)
        tr = sum((GMk[i][i] for i in range(d)), Fraction(0, 1))
        coeffs.append(-tr / k)
    return tuple(coeffs)


def dissect_bimatrix(
    A_rows: Sequence[Sequence[Any]],
    B_rows: Sequence[Sequence[Any]],
    scope: str = "local_bimatrix",
    randomizer_contract: str = "IID_CSPRNG",
) -> Dict[str, Any]:
    """Permutation-, relabel-, and 90-degree-invariant exact algebraic dissector."""
    A = _to_frac_matrix(A_rows)
    B = _to_frac_matrix(B_rows)
    n, m = len(A), len(A[0])

    Sigma = [[(A[i][j] + B[i][j]) / 2 for j in range(m)] for i in range(n)]
    Delta = [[A[i][j] - B[i][j] for j in range(m)] for i in range(n)]

    row_sums = tuple(sorted(sum(Delta[i], Fraction(0, 1)) for i in range(n)))
    col_sums = tuple(sorted(sum((Delta[i][j] for i in range(n)), Fraction(0, 1)) for j in range(m)))
    row_ms = tuple(sorted(tuple(sorted(Delta[i])) for i in range(n)))
    col_ms = tuple(sorted(tuple(sorted(-Delta[i][j] for i in range(n))) for j in range(m)))
    sigma_row_means = [sum(Sigma[i], Fraction(0, 1)) / m for i in range(n)]

    p1_flat, p2_flat = len(set(row_sums)) == 1, len(set(col_sums)) == 1
    orbit_flat = len(set(row_ms)) == 1 and len(set(col_ms)) == 1 and len(set(sigma_row_means)) == 1

    grade = (
        "ORBIT_INVARIANT" if orbit_flat else
        "MEAN_EQUALIZING_ONLY" if (p1_flat and p2_flat) else
        "ONE_SIDED_EQUALIZING" if p1_flat else
        "NON_EQUALIZING"
    )

    all_vals = [Delta[i][j] for i in range(n) for j in range(m)]
    mean_d = sum(all_vals, Fraction(0, 1)) / (n * m)
    var_d = sum(((v - mean_d) ** 2 for v in all_vals), Fraction(0, 1)) / (n * m)

    return {
        "scope": scope,
        "provisional": True,
        "randomizer_contract": randomizer_contract,
        "shape": (n, m),
        "grade": grade,
        "warning_dissect_deeper": p1_flat and p2_flat,
        "rank": exact_rank(Delta),
        "nullity": exact_nullity(Delta),
        "row_sums": row_sums,
        "col_sums": col_sums,
        "cooperative_row_means": sigma_row_means,
        "cooperative_drift_varies": len(set(sigma_row_means)) > 1,
        "sign_topology": {
            "p1_win_deg": tuple(sorted(sum(1 for j in range(m) if Delta[i][j] > 0) for i in range(n))),
            "p2_win_deg": tuple(sorted(sum(1 for i in range(n) if Delta[i][j] < 0) for j in range(m))),
            "ties": sum(1 for i in range(n) for j in range(m) if Delta[i][j] == 0),
        },
        "row_multisets": row_ms,
        "gram_charpoly": exact_gram_charpoly(Delta),
        "summary_mean": mean_d,
        "summary_variance": var_d,
    }


def audit_supergame(parent_scope: str, children: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Re-evaluate locally certified games when nested inside a parent meta-game."""
    means = {name: Fraction(c["summary_mean"]) for name, c in children.items()}
    variances = {name: Fraction(c["summary_variance"]) for name, c in children.items()}
    all_orbit = all(c.get("grade") == "ORBIT_INVARIANT" for c in children.values())

    if len(set(means.values())) > 1:
        parent_grade = "NON_EQUALIZING"
        best_val = max(means.values())
        dominated = [name for name, m in means.items() if m < best_val]
        reason = f"Outside-option dominance: {dominated} strictly below max child mean {best_val}."
    elif len(set(variances.values())) > 1 or not all_orbit:
        parent_grade = "MEAN_EQUALIZING_ONLY"
        dominated = []
        reason = "Variance/distribution downgrade: children share mean but differ in spread or internal invariance."
    else:
        parent_grade = "ORBIT_INVARIANT"
        dominated = []
        reason = "All nested subgames share identical mean, variance, and orbit invariance."

    return {
        "scope": parent_scope,
        "provisional": True,
        "parent_grade": parent_grade,
        "child_means": means,
        "child_variances": variances,
        "strictly_dominated_children": dominated,
        "reason": reason,
    }


def _parse_tsv_records(text: str) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for line in text.lstrip("\ufeff").splitlines():
        s = line.strip()
        if not s or s.startswith("'"):
            continue
        parts = [p.strip() for p in s.split("\t")]
        if not parts or parts[0].startswith("'"):
            continue
        raw = parts[0].strip('"').strip("'")
        if raw.lower() in ("", "none", "null"):
            val = None
        else:
            try:
                val = Fraction(raw)
            except (ValueError, ZeroDivisionError):
                continue
        rec: Dict[str, Any] = {"outcome": val}
        for cell in parts[2:]:
            if ":" in cell:
                k, v = cell.split(":", 1)
                rec[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
        records.append(rec)
    return records


def enumerate_simple_cycles_dfs(adjacency: Dict[str, set]) -> List[List[str]]:
    cycles: List[List[str]] = []
    for start in sorted(adjacency):
        on_path, path = {start}, [start]

        def dfs(node: str) -> None:
            for nxt in sorted(adjacency.get(node, ())):
                if nxt == start:
                    cycles.append(list(path))
                elif nxt > start and nxt not in on_path and nxt in adjacency:
                    on_path.add(nxt)
                    path.append(nxt)
                    dfs(nxt)
                    path.pop()
                    on_path.discard(nxt)

        dfs(start)
    return cycles


def detect_cycle_floyd(functional_next: Dict[str, str]) -> Optional[List[str]]:
    for start in sorted(functional_next):
        slow = functional_next.get(start)
        fast = functional_next.get(slow) if slow else None
        while slow is not None and fast is not None:
            if slow == fast:
                cyc = [slow]
                cur = functional_next[slow]
                while cur != slow:
                    cyc.append(cur)
                    cur = functional_next[cur]
                m_i = cyc.index(min(cyc))
                return cyc[m_i:] + cyc[:m_i]
            slow = functional_next.get(slow)
            fn = functional_next.get(fast)
            fast = functional_next.get(fn) if fn else None
    return None


def interaction_aligned_dominance(tsv_text: str, interaction_key: str = "interaction") -> Dict[str, Any]:
    """Exact dominance graph from paired-thinker net differences (immune to per-cell offsets)."""
    records = [r for r in _parse_tsv_records(tsv_text) if r["outcome"] is not None]
    by_inter: Dict[str, List[Dict[str, Any]]] = {}
    for r in records:
        if interaction_key in r:
            by_inter.setdefault(r[interaction_key], []).append(r)

    adj: Dict[str, set] = {}
    for group in by_inter.values():
        by_th: Dict[str, Tuple[str, Fraction]] = {}
        for r in group:
            th, opt = r.get("thinker"), r.get("option")
            if th is not None and opt is not None:
                prev_opt, prev_val = by_th.get(th, (opt, Fraction(0, 1)))
                by_th[th] = (prev_opt, prev_val + r["outcome"])
        if len(by_th) == 2:
            (_, (opt1, v1)), (_, (opt2, v2)) = list(by_th.items())
            net = v1 - v2
            if net > 0 and opt1 != opt2:
                adj.setdefault(opt1, set()).add(opt2)
            elif net < 0 and opt1 != opt2:
                adj.setdefault(opt2, set()).add(opt1)

    max_out = max((len(v) for v in adj.values()), default=0)
    if max_out <= 1 and adj:
        cyc = detect_cycle_floyd({k: next(iter(v)) for k, v in adj.items() if v})
        cycles, engine = ([cyc] if cyc else []), "floyd_o1"
    else:
        cycles, engine = enumerate_simple_cycles_dfs(adj), "dfs_complete"

    return {"adjacency": {k: sorted(v) for k, v in sorted(adj.items())}, "max_out_degree": max_out, "detector_used": engine, "cycles": cycles}


def analyze_branch_pool_petri_net(
    tsv_text: str, thinker: str = "person", branch_key: str = "party", pool_key: str = "pool"
) -> Dict[str, Any]:
    """Thinker-isolated, unit-safe branch-level Petri-net pool cycle analyzer."""
    delta: Dict[str, Dict[str, Fraction]] = {}
    pools: set = set()
    for r in _parse_tsv_records(tsv_text):
        if r["outcome"] is None or r.get("thinker") != thinker:
            continue
        b, p = r.get(branch_key), r.get(pool_key)
        if b is None or p is None:
            continue
        pools.add(p)
        delta.setdefault(b, {})
        delta[b][p] = delta[b].get(p, Fraction(0, 1)) + r["outcome"]

    pool_roles = {}
    for p in sorted(pools):
        prods = {b: vec[p] for b, vec in delta.items() if vec.get(p, 0) > 0}
        cons = {b: -vec[p] for b, vec in delta.items() if vec.get(p, 0) < 0}
        pool_roles[p] = {
            "producers": prods, "consumers": cons,
            "conserved": sum(prods.values(), Fraction(0, 1)) == sum(cons.values(), Fraction(0, 1)),
            "is_one_to_one": len(prods) == 1 and len(cons) == 1,
        }

    one_to_one = {p for p, info in pool_roles.items() if info["is_one_to_one"]}
    adj: Dict[str, set] = {}
    edge_flux: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for b, vec in delta.items():
        for pi in (p for p in one_to_one if vec.get(p, 0) < 0):
            for po in (p for p in one_to_one if vec.get(p, 0) > 0):
                adj.setdefault(pi, set()).add(po)
                edge_flux[(pi, po)] = {"via_branch": b, "consumed": -vec[pi], "produced": vec[po], "matched_flux": min(-vec[pi], vec[po])}

    max_out = max((len(v) for v in adj.values()), default=0)
    if max_out <= 1 and adj:
        cyc = detect_cycle_floyd({k: next(iter(v)) for k, v in adj.items() if v})
        cycles, engine = ([cyc] if cyc else []), "floyd_o1"
    else:
        cycles, engine = enumerate_simple_cycles_dfs(adj), "dfs_complete"

    return {
        "thinker": thinker, "incidence": delta, "pool_roles": pool_roles, "edge_flux": edge_flux,
        "max_out_degree": max_out, "detector_used": engine, "cycles": cycles, "is_perpendicular": len(cycles) > 0,
    }


def audit_channel_independence(observations: Sequence[Tuple[Any, Any]]) -> Dict[str, Any]:
    """Exact Fraction test of P(A=a, B=b) == P(A=a) * P(B=b)."""
    n = len(observations)
    if n == 0:
        return {"independent": True, "n": 0, "violations": []}
    cnt_a = Counter(a for a, _ in observations)
    cnt_b = Counter(b for _, b in observations)
    cnt_ab = Counter(observations)
    violations = []
    for a, ca in sorted(cnt_a.items()):
        pa = Fraction(ca, n)
        for b, cb in sorted(cnt_b.items()):
            pb = Fraction(cb, n)
            pab = Fraction(cnt_ab[(a, b)], n)
            if pab != pa * pb:
                violations.append({"pair": (a, b), "p_joint": pab, "p_prod": pa * pb})
    return {"independent": len(violations) == 0, "n": n, "n_a": len(cnt_a), "n_b": len(cnt_b), "violations": violations}
'''

KERNELS_V14 = r'''"""Verified Exact-Integer / Rational Combat Kernels (v14)."""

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
'''

TEST_V14 = r'''"""Exhaustive Exact-Rational Verification Suite for zero-voc (v14)."""

from fractions import Fraction
import unittest

from audit_v14 import (
    analyze_branch_pool_petri_net,
    audit_channel_independence,
    audit_supergame,
    dissect_bimatrix,
    interaction_aligned_dominance,
)
from kernels_v14 import (
    Asymmetric3SCirculation,
    IntegerSlider3DKernel,
    SiphonMinKernel,
    Z3CubedHaarKernel,
)
from stream_v14 import COLLAPSE_MEAN, COLLAPSE_SUM, ConsequenceStream

DEMON_CRUSADE_TSV = """' tier: I_DemonCrusade
-2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cknight"
-1\t[]\t"interaction":"1"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dvampire"
2\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cshield"
-2\t[]\t"interaction":"2"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cshield"\t"vs":"Dvampire"
4\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dvampire"\t"vs":"Cpriest"
7\t[]\t"interaction":"3"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dvampire"
-1\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"Blood"\t"option":"Dghoul"\t"vs":"Cknight"
-4\t[]\t"interaction":"4"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dghoul"
-2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dghoul"\t"vs":"Cshield"
0\t[]\t"interaction":"5"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cshield"\t"vs":"Dghoul"
-2\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dghoul"\t"vs":"Cpriest"
-1\t[]\t"interaction":"6"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dghoul"
-2\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cknight"
0\t[]\t"interaction":"7"\t"thinker":"RNG"\t"pool":"Steel"\t"option":"Cknight"\t"vs":"Dzombie"
-1\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cshield"
1\t[]\t"interaction":"8"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cshield"\t"vs":"Dzombie"
-1\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"Flesh"\t"option":"Dzombie"\t"vs":"Cpriest"
-5\t[]\t"interaction":"9"\t"thinker":"RNG"\t"pool":"Faith"\t"option":"Cpriest"\t"vs":"Dzombie"
"""

THREE_PARTIES_TSV = """' tier: N_ThreeParties
-2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"1"\t"thinker":"person"\t"pool":"faith"\t"party":"archers"
-1\t[]\t"interaction":"1"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"archers"
-1\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"2"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
-2\t[]\t"interaction":"2"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"archers"
0\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"3"\t"thinker":"person"\t"pool":"faith"\t"party":"archers"
0\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"HP"\t"party":"archers"
-1\t[]\t"interaction":"4"\t"thinker":"person"\t"pool":"reload"\t"party":"archers"
2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"5"\t"thinker":"person"\t"pool":"stamina"\t"party":"healers"
4\t[]\t"interaction":"5"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"healers"
4\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"6"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"6"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"healers"
0\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
2\t[]\t"interaction":"7"\t"thinker":"person"\t"pool":"stamina"\t"party":"healers"
0\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"HP"\t"party":"healers"
-1\t[]\t"interaction":"8"\t"thinker":"person"\t"pool":"faith"\t"party":"healers"
-2\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
2\t[]\t"interaction":"9"\t"thinker":"person"\t"pool":"reload"\t"party":"lancers"
-1\t[]\t"interaction":"9"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"lancers"
-1\t[]\t"interaction":"10"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"10"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
-2\t[]\t"interaction":"10"\t"thinker":"RNG"\t"pool":"boss_HP"\t"party":"lancers"
0\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
2\t[]\t"interaction":"11"\t"thinker":"person"\t"pool":"reload"\t"party":"lancers"
0\t[]\t"interaction":"12"\t"thinker":"person"\t"pool":"HP"\t"party":"lancers"
-1\t[]\t"interaction":"12"\t"thinker":"person"\t"pool":"stamina"\t"party":"lancers"
"""


class TestSparringDiffGuardrails(unittest.TestCase):

    def test_row2_petri_net_exact_4_4_4_and_floyd_precondition(self):
        res = analyze_branch_pool_petri_net(THREE_PARTIES_TSV, thinker="person", branch_key="party")
        self.assertTrue(res["is_perpendicular"])
        self.assertEqual(res["detector_used"], "floyd_o1")
        self.assertEqual(res["cycles"], [["faith", "stamina", "reload"]])
        self.assertFalse(res["pool_roles"]["HP"]["is_one_to_one"])
        for edge in (("reload", "faith"), ("faith", "stamina"), ("stamina", "reload")):
            self.assertEqual(res["edge_flux"][edge]["matched_flux"], Fraction(4, 1))

    def test_row3_demon_crusade_aligned_dominance_ignores_per_cell_offsets(self):
        dom = interaction_aligned_dominance(DEMON_CRUSADE_TSV)
        self.assertEqual(dom["adjacency"]["Dghoul"], ["Cknight"])
        self.assertEqual(dom["adjacency"]["Dvampire"], ["Cshield"])
        self.assertEqual(dom["adjacency"]["Dzombie"], ["Cpriest"])
        self.assertEqual(dom["detector_used"], "dfs_complete")
        self.assertEqual(len(dom["cycles"]), 5)

    def test_row4_and_row8_lazy_stream_pluggable_collapse_and_ragged_lists(self):
        s = ConsequenceStream(scope="RaggedLottery", randomizer_contract="IID_CSPRNG")
        for line in [
            '3\t[]\t"option":"opt1"\t"state":"a"',
            '0\t[]\t"option":"opt1"\t"state":"b"',
            '0\t[]\t"option":"opt1"\t"state":"c"',
            '2\t[]\t"option":"opt2"\t"state":"x"',
            '0\t[]\t"option":"opt2"\t"state":"y"',
        ]:
            s << line
        self.assertEqual(s.measure(1, axes=["option"], collapse=COLLAPSE_SUM), {"opt1": Fraction(3, 1), "opt2": Fraction(2, 1)})
        self.assertEqual(s.measure(1, axes=["option"], collapse=COLLAPSE_MEAN), {"opt1": Fraction(1, 1), "opt2": Fraction(1, 1)})
        cert = s.certify_branches(axis="option")
        self.assertEqual(cert["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertTrue(cert["provisional"])

        rep = ConsequenceStream()
        for i in range(500):
            rep << f'1\t[]\t"interaction":"{i}"\t"option":"Rock"\t"vs":"Scissors"'
        self.assertEqual(len(rep.cells), 1)
        self.assertEqual(rep.measure(0, collapse=COLLAPSE_SUM), Fraction(500, 1))
        self.assertEqual(rep.measure(0, collapse=COLLAPSE_MEAN), Fraction(1, 1))

    def test_row7_label_invariant_bimatrix_dissector_and_gram_charpoly(self):
        rps_A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]
        rps_B = [[-x for x in r] for r in rps_A]
        dg_A = [[2, -1, -1], [-1, 2, -1], [-1, -1, 2]]
        dg_B = [[-x for x in r] for r in dg_A]
        dc_A = [[-2, 2, 4], [-1, -2, -2], [-2, -1, -1]]
        dc_B = [[-1, -2, 7], [-4, 0, -1], [0, 1, -5]]
        tj_A = [[-1, -1, 1], [-1, -1, 1], [1, -1, -1], [-1, 2, -1]]
        tj_B = [[-1, 1, -1], [0, 0, -1], [-1, -1, 1], [0, -1, 1]]

        c_rps = dissect_bimatrix(rps_A, rps_B, scope="E_RPS")
        c_dg = dissect_bimatrix(dg_A, dg_B, scope="G_DiceGuess")
        c_dc = dissect_bimatrix(dc_A, dc_B, scope="I_DemonCrusade")
        c_tj = dissect_bimatrix(tj_A, tj_B, scope="TierJ_4x3")

        self.assertEqual(c_rps["grade"], "ORBIT_INVARIANT")
        self.assertEqual(c_dg["grade"], "ORBIT_INVARIANT")
        self.assertEqual(c_dc["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertEqual(c_tj["grade"], "MEAN_EQUALIZING_ONLY")
        self.assertEqual(c_dc["sign_topology"], c_dg["sign_topology"])
        self.assertEqual(c_rps["gram_charpoly"], (Fraction(1), Fraction(-24), Fraction(144), Fraction(0)))
        self.assertEqual(c_dg["gram_charpoly"], (Fraction(1), Fraction(-72), Fraction(1296), Fraction(0)))
        self.assertEqual(c_dc["gram_charpoly"], (Fraction(1), Fraction(-64), Fraction(900), Fraction(0)))
        self.assertEqual(c_tj["gram_charpoly"], (Fraction(1), Fraction(-36), Fraction(240), Fraction(0)))
        self.assertEqual(c_tj["cooperative_row_means"], [Fraction(-1, 3), Fraction(-1, 3), Fraction(-1, 3), Fraction(0, 1)])
        self.assertEqual(c_dc["cooperative_row_means"], [Fraction(4, 3), Fraction(-5, 3), Fraction(-4, 3)])

    def test_row9_supergame_parent_wrapping_defeasibility(self):
        rps_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(0, 1), "summary_variance": Fraction(2, 3)}
        slot_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(-1, 10), "summary_variance": Fraction(99, 100)}
        z3_cert = {"grade": "ORBIT_INVARIANT", "summary_mean": Fraction(0, 1), "summary_variance": Fraction(1676, 27)}

        escape = audit_supergame("TodayChoice_Casino", {"RPS": rps_cert, "SlotMachine": slot_cert})
        self.assertEqual(escape["parent_grade"], "NON_EQUALIZING")
        self.assertEqual(escape["strictly_dominated_children"], ["SlotMachine"])

        downgrade = audit_supergame("TodayChoice_Fair", {"RPS": rps_cert, "Z3_SpaceSim": z3_cert})
        self.assertEqual(downgrade["parent_grade"], "MEAN_EQUALIZING_ONLY")

    def test_row10_parallel_channel_independence_d6_vs_coset(self):
        d6_obs = [(face % 2, (face - 1) // 2) for face in range(1, 7)]
        self.assertTrue(audit_channel_independence(d6_obs)["independent"])
        c0 = Z3CubedHaarKernel.coset(0)
        self.assertTrue(audit_channel_independence([(w, s) for w, s, m in c0])["independent"])
        self.assertFalse(audit_channel_independence([((w, s), m) for w, s, m in c0])["independent"])


class TestExactIntegerKernelsV14(unittest.TestCase):

    def test_z3_cubed_haar_rank26_orbit_invariant_and_cosets(self):
        A, B = Z3CubedHaarKernel.payoff_matrices()
        cert = dissect_bimatrix(A, B, scope="Z3CubedHaar", randomizer_contract="IID_CSPRNG")
        self.assertEqual(cert["grade"], "ORBIT_INVARIANT")
        self.assertEqual(cert["rank"], 26)
        self.assertEqual(cert["nullity"], 1)
        self.assertFalse(cert["cooperative_drift_varies"])
        self.assertEqual(Z3CubedHaarKernel.coset_ev(0, 1), Fraction(2, 3))
        self.assertEqual(Z3CubedHaarKernel.coset_ev(1, 2), Fraction(2, 3))
        self.assertEqual(Z3CubedHaarKernel.coset_ev(2, 0), Fraction(2, 3))

    def test_integer_slider_3d_siphon_and_3s_circulation(self):
        k3 = IntegerSlider3DKernel(scale_m=4)
        grid = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
        for v1 in [(4, 0, 0), (4, 4, 0), (3, 1, 0), (4, 4, 4)]:
            self.assertEqual(sum((k3.resolve(v1, v2) for v2 in grid), Fraction(0, 1)), Fraction(0, 1))
        self.assertEqual(sum(k3.resolve_n_player([(4, 0, 0), (2, 4, 0), (0, 2, 4)]), Fraction(0, 1)), Fraction(0, 1))

        sm = SiphonMinKernel(scale_m=4)
        self.assertEqual(sum((sm.resolve((3, 2, 1), v2) for v2 in grid), Fraction(0, 1)), Fraction(0, 1))
        self.assertEqual(sum(sm.resolve_triple_siphon((4, 1, 0), (0, 3, 2), (2, 2, 4)), Fraction(0, 1)), Fraction(0, 1))

        for j in range(4):
            for s in range(5):
                self.assertEqual(sum(Asymmetric3SCirculation.resolve_3player_weighted(i, j, s)[0] for i in range(3)), 0)


if __name__ == "__main__":
    unittest.main()
'''

FILES = {
    "README.md": README_MD,
    "SPEC_v14.md": SPEC_V14,
    "SPARRING_DIFF.md": SPARRING_DIFF,
    "stream_v14.py": STREAM_V14,
    "audit_v14.py": AUDIT_V14,
    "kernels_v14.py": KERNELS_V14,
    "test_v14.py": TEST_V14,
}


def main() -> None:
    out_dir = Path("zero-voc")
    out_dir.mkdir(exist_ok=True)
    for name, content in FILES.items():
        (out_dir / name).write_text(content, encoding="utf-8")

    zip_path = Path("zero_voc_v14.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in FILES:
            zf.write(out_dir / name, arcname=f"zero-voc/{name}")

    print(f"Created {out_dir}/ and {zip_path} ({zip_path.stat().st_size} bytes).")
    res = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_v14.py"], cwd=out_dir)
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()