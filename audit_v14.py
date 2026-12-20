"""Label-Invariant Exact-Rational Dissector & Structural Auditors (v14)."""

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
