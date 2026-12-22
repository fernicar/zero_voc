"""Upgrade zero_voc to v14.1: Subtraction-Free Commutative Monoid Core."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

MONOID_V14 = r'''"""Subtraction-Free Commutative Monoid Engine (zero_voc v14.1).

Extirpates non-commutative, non-associative subtraction (A - B) from the core
evaluator (SPARRING_DIFF Row #12). Every core operation uses ONLY:
  1. Commutative, associative monoid addition ``+`` (CommutativeCell)
  2. Symmetric N-ary set equality ``all_equal`` (scales to any N >= 1)
  3. Pure order comparison ``>`` (offset-invariant dominance for any N >= 2)
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple


class CommutativeCell:
    """Exact-rational commutative monoid (M, +, 0). No subtraction defined."""

    __slots__ = ("count", "absent_count", "total", "l1_total", "hist")

    def __init__(self) -> None:
        self.count: int = 0
        self.absent_count: int = 0
        self.total: Fraction = Fraction(0, 1)
        self.l1_total: Fraction = Fraction(0, 1)
        self.hist: Counter = Counter()

    def add(self, val: Optional[Fraction], weight: int = 1) -> "CommutativeCell":
        if val is None:
            self.absent_count += weight
            return self
        v = Fraction(val)
        self.count += weight
        self.total += v * weight
        self.l1_total += abs(v) * weight
        self.hist[v] += weight
        return self

    def __add__(self, other: "CommutativeCell") -> "CommutativeCell":
        out = CommutativeCell()
        out.count = self.count + other.count
        out.absent_count = self.absent_count + other.absent_count
        out.total = self.total + other.total
        out.l1_total = self.l1_total + other.l1_total
        out.hist = self.hist + other.hist
        return out

    @property
    def has_fog(self) -> bool:
        return self.absent_count > 0

    @property
    def mean(self) -> Optional[Fraction]:
        return (self.total / self.count) if self.count else None

    @property
    def l1_mean(self) -> Optional[Fraction]:
        return (self.l1_total / self.count) if self.count else None

    @property
    def pmf(self) -> Tuple[Tuple[Fraction, Fraction], ...]:
        if not self.count:
            return ()
        return tuple(sorted((v, Fraction(c, self.count)) for v, c in self.hist.items()))

    def __repr__(self) -> str:
        fog = f", fog={self.absent_count}" if self.absent_count else ""
        return f"CommutativeCell(mean={self.mean}, sum={self.total}, n={self.count}{fog})"


COLLAPSE_CELL: Callable[[CommutativeCell], CommutativeCell] = lambda c: c
COLLAPSE_SUM: Callable[[CommutativeCell], Fraction] = lambda c: c.total
COLLAPSE_MEAN: Callable[[CommutativeCell], Optional[Fraction]] = lambda c: c.mean
COLLAPSE_PMF: Callable[[CommutativeCell], Tuple[Tuple[Fraction, Fraction], ...]] = lambda c: c.pmf


def all_equal(values: Iterable[Any]) -> bool:
    """Symmetric, order-independent N-ary equivalence check."""
    vals = list(values)
    if len(vals) <= 1:
        return True
    first = vals[0]
    return all(v == first for v in vals[1:])


def _parse_exact(token: str) -> Optional[Fraction]:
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


def _apply_mods(val: Fraction, mod_str: str) -> Fraction:
    s = mod_str.strip().strip('"').strip("'")
    if not (s.startswith("[") and s.endswith("]")):
        return val
    res = val
    for entry in (e.strip() for e in s[1:-1].replace(",", ";").split(";") if e.strip()):
        if ":" in entry:
            kind, amt_s = entry.split(":", 1)
            amt = _parse_exact(amt_s)
            if amt is not None:
                res = (res * amt) if kind.strip() in ("scale", "count") else (res + amt)
    return res


def detect_cycle_floyd(functional_next: Dict[str, str]) -> Optional[List[str]]:
    """O(1)-memory Floyd's Tortoise & Hare — provably exact on out-degree <= 1 graphs."""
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


def enumerate_simple_cycles_dfs(adjacency: Dict[str, set]) -> List[List[str]]:
    """Complete min-rooted DFS enumeration for arbitrary multi-out-degree graphs."""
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


class MonoidEngine:
    """Unified, self-similar, subtraction-free evaluator for any N >= 1."""

    def __init__(self, scope: str = "local_node", randomizer_contract: str = "UNSPECIFIED") -> None:
        self.scope = scope
        self.randomizer_contract = randomizer_contract
        self.meta: Dict[str, str] = {}
        self.records: List[Dict[str, Any]] = []
        self.decimal_tokens: List[str] = []

    def __lshift__(self, line: str) -> "MonoidEngine":
        s = line.strip().lstrip("\ufeff")
        if not s:
            return self
        if s.startswith("'"):
            content = s[1:].strip()
            if ":" in content:
                k, v = content.split(":", 1)
                self.meta[k.strip()] = v.strip()
            return self
        parts = [p.strip() for p in s.split("\t")]
        if not parts or parts[0].startswith("'"):
            return self
        raw0 = parts[0].strip('"').strip("'")
        val = _parse_exact(raw0)
        if val is None and raw0.lower() not in ("", "none", "null"):
            return self
        if "." in raw0 and raw0 not in self.decimal_tokens:
            self.decimal_tokens.append(raw0)
        if val is not None and len(parts) > 1 and parts[1]:
            val = _apply_mods(val, parts[1])

        tags: Dict[str, str] = {}
        for cell in parts[2:]:
            if ":" in cell:
                k, v = cell.split(":", 1)
                tags[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

        if str(tags.get("is_phantom", "false")).lower() == "true":
            val = None

        self.records.append({"outcome": val, "tags": tags})
        return self

    @classmethod
    def from_tsv(cls, text: str, scope: str = "local_node", randomizer_contract: str = "UNSPECIFIED") -> "MonoidEngine":
        eng = cls(scope=scope, randomizer_contract=randomizer_contract)
        for line in text.lstrip("\ufeff").splitlines():
            eng << line
        if "tier" in eng.meta and scope == "local_node":
            eng.scope = eng.meta["tier"]
        return eng

    def _matching(self, filter_tags: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
        if not filter_tags:
            return self.records
        return [r for r in self.records if all(r["tags"].get(k) == v for k, v in filter_tags.items())]

    def distinct_values(self, axis: str, filter_tags: Optional[Dict[str, str]] = None, active_only: bool = True) -> List[str]:
        vals = set()
        for r in self._matching(filter_tags):
            if active_only and r["outcome"] is None:
                continue
            if axis in r["tags"]:
                vals.add(r["tags"][axis])
        return sorted(vals)

    def auto_axes(self, filter_tags: Optional[Dict[str, str]] = None) -> List[str]:
        val_sets: Dict[str, set] = defaultdict(set)
        for r in self._matching(filter_tags):
            if r["outcome"] is None:
                continue
            for k, v in r["tags"].items():
                if k not in ("interaction", "tick", "timestamp", "is_phantom"):
                    val_sets[k].add(v)
        ranked = [(len(vs), k) for k, vs in val_sets.items() if len(vs) >= 2]
        ranked.sort()
        return [k for _, k in ranked]

    def measure(
        self,
        dim: int = 0,
        axes: Optional[Sequence[str]] = None,
        collapse: Callable[[CommutativeCell], Any] = COLLAPSE_CELL,
        filter_tags: Optional[Dict[str, str]] = None,
    ) -> Any:
        chosen = (list(axes) if axes is not None else self.auto_axes(filter_tags))[:dim]
        recs = self._matching(filter_tags)
        if not chosen:
            agg = CommutativeCell()
            for r in recs:
                agg.add(r["outcome"])
            return collapse(agg)

        raw: Dict[str, Any] = {}
        for r in recs:
            path = [r["tags"].get(ax, "_") for ax in chosen]
            cur = raw
            for p in path[:-1]:
                cur = cur.setdefault(p, {})
            leaf = path[-1]
            if leaf not in cur:
                cur[leaf] = CommutativeCell()
            cur[leaf].add(r["outcome"])

        def _apply(node: Any) -> Any:
            if isinstance(node, CommutativeCell):
                return collapse(node)
            return {k: _apply(v) for k, v in sorted(node.items())}

        return _apply(raw)

    def audit_seat(
        self,
        seat: str,
        choice_axis: str = "option",
        participant_axis: str = "thinker",
        interaction_axis: str = "interaction",
        filter_tags: Optional[Dict[str, str]] = None,
        exclude_pools: Optional[Sequence[str]] = None,
    ) -> Dict[str, Any]:
        """ONE self-similar audit for ANY N >= 1 participants — ZERO subtraction!"""
        ex = set(exclude_pools or ())
        recs = [r for r in self._matching(filter_tags) if r["tags"].get("pool") not in ex]
        by_inter: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for idx, r in enumerate(recs):
            ik = r["tags"].get(interaction_axis, f"__row_{idx}")
            by_inter[ik].append(r)

        choice_inters: Dict[str, set] = defaultdict(set)
        has_fog = False
        for ik, group in by_inter.items():
            for r in group:
                if r["outcome"] is None:
                    has_fog = True
                    continue
                if r["tags"].get(participant_axis) == seat and choice_axis in r["tags"]:
                    choice_inters[r["tags"][choice_axis]].add(ik)

        if len(choice_inters) <= 1:
            return {
                "scope": self.scope, "seat": seat, "provisional": True,
                "randomizer_contract": self.randomizer_contract,
                "grade": "DEGENERATE", "has_fog": has_fog, "n_choices": len(choice_inters),
                "own_means": {}, "cross_participant_parity": True,
                "drift_constant": True, "common_slice_means": [], "per_choice": {},
            }

        per_choice: Dict[str, Dict[str, Any]] = {}
        own_cells: Dict[str, CommutativeCell] = {}
        cross_mean_all_ok = True
        cross_pmf_all_ok = True
        common_means: List[Fraction] = []

        for ch, iks in sorted(choice_inters.items()):
            by_part: Dict[str, CommutativeCell] = defaultdict(CommutativeCell)
            for ik in iks:
                inter_part_sum: Dict[str, Fraction] = {}
                for r in by_inter[ik]:
                    if r["outcome"] is None:
                        continue
                    p = r["tags"].get(participant_axis)
                    if p is not None:
                        inter_part_sum[p] = inter_part_sum.get(p, Fraction(0, 1)) + r["outcome"]
                for p, tot in inter_part_sum.items():
                    by_part[p].add(tot)

            part_means = {p: c.mean for p, c in sorted(by_part.items()) if c.mean is not None}
            part_pmfs = {p: c.pmf for p, c in sorted(by_part.items()) if c.count > 0}
            c_mean_ok = all_equal(part_means.values())
            c_pmf_ok = all_equal(part_pmfs.values())
            cross_mean_all_ok = cross_mean_all_ok and c_mean_ok
            cross_pmf_all_ok = cross_pmf_all_ok and c_pmf_ok
            if c_mean_ok and part_means:
                common_means.append(next(iter(part_means.values())))
            if seat in by_part:
                own_cells[ch] = by_part[seat]
            per_choice[ch] = {"participant_means": part_means, "cross_mean_parity": c_mean_ok, "cross_pmf_parity": c_pmf_ok}

        own_means = {ch: c.mean for ch, c in own_cells.items()}
        own_pmfs = {ch: c.pmf for ch, c in own_cells.items()}
        own_mean_eq = all_equal(own_means.values())
        own_pmf_eq = all_equal(own_pmfs.values())
        drift_constant = cross_mean_all_ok and all_equal(common_means)

        if cross_mean_all_ok and own_pmf_eq and cross_pmf_all_ok and drift_constant:
            grade = "ORBIT_INVARIANT"
        elif cross_mean_all_ok and own_mean_eq:
            grade = "MEAN_EQUALIZING_ONLY"
        elif cross_mean_all_ok:
            grade = "CROSS_PARITY_VARYING_DRIFT"
        elif own_mean_eq:
            grade = "OWN_LEDGER_EQUALIZING_ONLY"
        else:
            grade = "NON_EQUALIZING"

        return {
            "scope": self.scope, "seat": seat, "provisional": True,
            "randomizer_contract": self.randomizer_contract,
            "grade": grade,
            "warning_dissect_deeper": grade in ("ORBIT_INVARIANT", "MEAN_EQUALIZING_ONLY", "CROSS_PARITY_VARYING_DRIFT"),
            "has_fog": has_fog, "n_choices": len(choice_inters),
            "own_means": own_means, "own_mean_equal": own_mean_eq, "own_pmf_equal": own_pmf_eq,
            "cross_participant_parity": cross_mean_all_ok, "cross_participant_pmf_parity": cross_pmf_all_ok,
            "drift_constant": drift_constant, "common_slice_means": common_means, "per_choice": per_choice,
        }

    def audit_dominance_cycles(
        self,
        participant_axis: str = "thinker",
        choice_axis: str = "option",
        interaction_axis: str = "interaction",
        filter_tags: Optional[Dict[str, str]] = None,
        exclude_pools: Optional[Sequence[str]] = None,
    ) -> Dict[str, Any]:
        """N-participant dominance graph via pure order `mean_i > mean_j` (ZERO subtraction)."""
        ex = set(exclude_pools or ())
        recs = [r for r in self._matching(filter_tags) if r["outcome"] is not None and r["tags"].get("pool") not in ex]
        by_inter: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for idx, r in enumerate(recs):
            ik = r["tags"].get(interaction_axis, f"__row_{idx}")
            by_inter[ik].append(r)

        profile_cells: Dict[Tuple[Tuple[str, str], ...], Dict[str, CommutativeCell]] = defaultdict(lambda: defaultdict(CommutativeCell))
        for group in by_inter.values():
            inter_part_opt: Dict[str, str] = {}
            inter_part_sum: Dict[str, Fraction] = {}
            for r in group:
                p, o = r["tags"].get(participant_axis), r["tags"].get(choice_axis)
                if p is not None and o is not None:
                    inter_part_opt[p] = o
                    inter_part_sum[p] = inter_part_sum.get(p, Fraction(0, 1)) + r["outcome"]
            if len(inter_part_opt) >= 2:
                profile = tuple(sorted(inter_part_opt.items()))
                for p, tot in inter_part_sum.items():
                    profile_cells[profile][p].add(tot)

        adj: Dict[str, set] = {}
        for profile, pcells in profile_cells.items():
            opt_of = dict(profile)
            parts = sorted(pcells.keys())
            for i in range(len(parts)):
                for j in range(i + 1, len(parts)):
                    pi, pj = parts[i], parts[j]
                    mi, mj = pcells[pi].mean, pcells[pj].mean
                    oi, oj = opt_of[pi], opt_of[pj]
                    if mi is None or mj is None or oi == oj:
                        continue
                    if mi > mj:
                        adj.setdefault(oi, set()).add(oj)
                    elif mj > mi:
                        adj.setdefault(oj, set()).add(oi)

        max_out = max((len(v) for v in adj.values()), default=0)
        if max_out <= 1 and adj:
            cyc = detect_cycle_floyd({k: next(iter(v)) for k, v in adj.items() if v})
            cycles, engine = ([cyc] if cyc else []), "floyd_o1"
        else:
            cycles, engine = enumerate_simple_cycles_dfs(adj), "dfs_complete"
        return {"adjacency": {k: sorted(v) for k, v in sorted(adj.items())}, "max_out_degree": max_out, "detector_used": engine, "cycles": cycles}

    def audit_pool_petri_net(self, seat: str = "person", branch_axis: str = "party", pool_axis: str = "pool") -> Dict[str, Any]:
        delta: Dict[str, Dict[str, Fraction]] = defaultdict(dict)
        pools: set = set()
        for r in self.records:
            if r["outcome"] is None or r["tags"].get("thinker") != seat:
                continue
            b, p = r["tags"].get(branch_axis), r["tags"].get(pool_axis)
            if b is None or p is None:
                continue
            pools.add(p)
            delta[b][p] = delta[b].get(p, Fraction(0, 1)) + r["outcome"]

        pool_roles: Dict[str, Dict[str, Any]] = {}
        for p in sorted(pools):
            prods = {b: vec[p] for b, vec in delta.items() if vec.get(p, 0) > 0}
            cons = {b: abs(vec[p]) for b, vec in delta.items() if vec.get(p, 0) < 0}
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
                    edge_flux[(pi, po)] = {"via_branch": b, "consumed": abs(vec[pi]), "produced": vec[po], "matched_flux": min(abs(vec[pi]), vec[po])}

        max_out = max((len(v) for v in adj.values()), default=0)
        if max_out <= 1 and adj:
            cyc = detect_cycle_floyd({k: next(iter(v)) for k, v in adj.items() if v})
            cycles, engine = ([cyc] if cyc else []), "floyd_o1"
        else:
            cycles, engine = enumerate_simple_cycles_dfs(adj), "dfs_complete"

        return {"seat": seat, "pool_roles": pool_roles, "edge_flux": edge_flux, "max_out_degree": max_out, "detector_used": engine, "cycles": cycles, "is_perpendicular": len(cycles) > 0}

    @staticmethod
    def audit_supergame(parent_scope: str, children: Dict[str, "MonoidEngine"], seat: Optional[str] = None) -> Dict[str, Any]:
        ft = {"thinker": seat} if seat is not None else None
        cells = {name: eng.measure(0, filter_tags=ft) for name, eng in children.items()}
        means = {name: c.mean for name, c in cells.items() if c.mean is not None}
        pmfs = {name: c.pmf for name, c in cells.items() if c.count > 0}
        if len(means) <= 1:
            grade, dominated = "DEGENERATE", []
        elif not all_equal(means.values()):
            best = max(means.values())
            grade, dominated = "NON_EQUALIZING", [n for n, m in means.items() if m < best]
        elif all_equal(pmfs.values()):
            grade, dominated = "ORBIT_INVARIANT", []
        else:
            grade, dominated = "MEAN_EQUALIZING_ONLY", []
        return {"scope": parent_scope, "seat": seat, "provisional": True, "parent_grade": grade, "child_means": means, "strictly_dominated_children": dominated}
'''

TEST_MONOID = r'''"""Verify subtraction-free MonoidEngine across N=1, N=2, N=3, multi-party, ragged, and nested games."""

from fractions import Fraction
import unittest

from monoid_v14 import CommutativeCell, MonoidEngine


class TestSubtractionFreeMonoidEngine(unittest.TestCase):

    def test_commutative_and_associative_monoid_laws_no_sub(self):
        a = CommutativeCell().add(Fraction(1, 2)).add(Fraction(-3, 4))
        b = CommutativeCell().add(Fraction(5, 1))
        c = CommutativeCell().add(None).add(Fraction(1, 2))
        self.assertFalse(hasattr(a, "__sub__"))
        ab, ba = a + b, b + a
        self.assertEqual((ab.count, ab.total, ab.pmf), (ba.count, ba.total, ba.pmf))
        lhs, rhs = (a + b) + c, a + (b + c)
        self.assertEqual((lhs.count, lhs.absent_count, lhs.total, lhs.pmf),
                         (rhs.count, rhs.absent_count, rhs.total, rhs.pmf))
        self.assertTrue(lhs.has_fog)

    def test_n1_single_seat_and_n2_rps_same_unified_api(self):
        coin = MonoidEngine.from_tsv(
            '1\t\t"interaction":"1"\t"thinker":"person"\t"option":"H"\t"vs":"h"\n'
            '0\t\t"interaction":"2"\t"thinker":"person"\t"option":"H"\t"vs":"t"\n'
            '0\t\t"interaction":"3"\t"thinker":"person"\t"option":"T"\t"vs":"h"\n'
            '1\t\t"interaction":"4"\t"thinker":"person"\t"option":"T"\t"vs":"t"\n'
        )
        self.assertEqual(coin.audit_seat("person")["grade"], "ORBIT_INVARIANT")

        rps = MonoidEngine.from_tsv(
            '0\t\t"interaction":"1"\t"thinker":"person"\t"option":"R"\t"vs":"R"\n'
            '0\t\t"interaction":"1"\t"thinker":"RNG"\t"option":"R"\t"vs":"R"\n'
            '-1\t\t"interaction":"2"\t"thinker":"person"\t"option":"R"\t"vs":"P"\n'
            '1\t\t"interaction":"2"\t"thinker":"RNG"\t"option":"P"\t"vs":"R"\n'
            '1\t\t"interaction":"3"\t"thinker":"person"\t"option":"R"\t"vs":"S"\n'
            '-1\t\t"interaction":"3"\t"thinker":"RNG"\t"option":"S"\t"vs":"R"\n'
            '1\t\t"interaction":"4"\t"thinker":"person"\t"option":"P"\t"vs":"R"\n'
            '-1\t\t"interaction":"4"\t"thinker":"RNG"\t"option":"R"\t"vs":"P"\n'
            '0\t\t"interaction":"5"\t"thinker":"person"\t"option":"P"\t"vs":"P"\n'
            '0\t\t"interaction":"5"\t"thinker":"RNG"\t"option":"P"\t"vs":"P"\n'
            '-1\t\t"interaction":"6"\t"thinker":"person"\t"option":"P"\t"vs":"S"\n'
            '1\t\t"interaction":"6"\t"thinker":"RNG"\t"option":"S"\t"vs":"P"\n'
            '-1\t\t"interaction":"7"\t"thinker":"person"\t"option":"S"\t"vs":"R"\n'
            '1\t\t"interaction":"7"\t"thinker":"RNG"\t"option":"R"\t"vs":"S"\n'
            '1\t\t"interaction":"8"\t"thinker":"person"\t"option":"S"\t"vs":"P"\n'
            '-1\t\t"interaction":"8"\t"thinker":"RNG"\t"option":"P"\t"vs":"S"\n'
            '0\t\t"interaction":"9"\t"thinker":"person"\t"option":"S"\t"vs":"S"\n'
            '0\t\t"interaction":"9"\t"thinker":"RNG"\t"option":"S"\t"vs":"S"\n'
        )
        self.assertEqual(rps.audit_seat("person")["grade"], "ORBIT_INVARIANT")
        self.assertEqual(rps.audit_seat("RNG")["grade"], "ORBIT_INVARIANT")
        self.assertEqual(rps.audit_dominance_cycles()["cycles"], [["P", "R", "S"]])

    def test_demon_crusade_crippled_rps_and_n3_zero_subtraction(self):
        dc = MonoidEngine.from_tsv(
            '-2\t\t"interaction":"1"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cknight"\n'
            '-1\t\t"interaction":"1"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dvampire"\n'
            '2\t\t"interaction":"2"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cshield"\n'
            '-2\t\t"interaction":"2"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dvampire"\n'
            '4\t\t"interaction":"3"\t"thinker":"person"\t"option":"Dvampire"\t"vs":"Cpriest"\n'
            '7\t\t"interaction":"3"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dvampire"\n'
            '-1\t\t"interaction":"4"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cknight"\n'
            '-4\t\t"interaction":"4"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"5"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cshield"\n'
            '0\t\t"interaction":"5"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"6"\t"thinker":"person"\t"option":"Dghoul"\t"vs":"Cpriest"\n'
            '-1\t\t"interaction":"6"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dghoul"\n'
            '-2\t\t"interaction":"7"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cknight"\n'
            '0\t\t"interaction":"7"\t"thinker":"RNG"\t"option":"Cknight"\t"vs":"Dzombie"\n'
            '-1\t\t"interaction":"8"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cshield"\n'
            '1\t\t"interaction":"8"\t"thinker":"RNG"\t"option":"Cshield"\t"vs":"Dzombie"\n'
            '-1\t\t"interaction":"9"\t"thinker":"person"\t"option":"Dzombie"\t"vs":"Cpriest"\n'
            '-5\t\t"interaction":"9"\t"thinker":"RNG"\t"option":"Cpriest"\t"vs":"Dzombie"\n'
        )
        res = dc.audit_seat("person")
        self.assertTrue(res["cross_participant_parity"])
        self.assertFalse(res["drift_constant"])
        self.assertEqual(res["common_slice_means"], [Fraction(-5, 3), Fraction(4, 3), Fraction(-4, 3)])
        self.assertEqual(len(dc.audit_dominance_cycles()["cycles"]), 5)

        g3 = MonoidEngine.from_tsv(
            '60\t\t"interaction":"1"\t"thinker":"Smash"\t"option":"W1"\n'
            '60\t\t"interaction":"1"\t"thinker":"Slice"\t"option":"L1"\n'
            '60\t\t"interaction":"1"\t"thinker":"Spike"\t"option":"T1"\n'
            '60\t\t"interaction":"2"\t"thinker":"Smash"\t"option":"W2"\n'
            '60\t\t"interaction":"2"\t"thinker":"Slice"\t"option":"L2"\n'
            '60\t\t"interaction":"2"\t"thinker":"Spike"\t"option":"T2"\n'
        )
        for th in ("Smash", "Slice", "Spike"):
            self.assertEqual(g3.audit_seat(th)["grade"], "ORBIT_INVARIANT")


if __name__ == "__main__":
    unittest.main()
'''

AUDIT_TSV_SUITE_UNIFIED = r'''"""Unified Subtraction-Free Batch Auditor for ./tsv/*.tsv (v14.1).

Uses ONE self-similar MonoidEngine path across N=1, N=2, N>=3, multi-party,
multi-pool, and fog-of-war TSVs — ZERO `A - B` subtraction, ZERO special-case matrix splits.
"""

from __future__ import annotations

from pathlib import Path
from monoid_v14 import MonoidEngine, all_equal


def audit_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    eng = MonoidEngine.from_tsv(text, scope=path.stem)
    thinkers = eng.distinct_values("thinker")
    parties = eng.distinct_values("party")

    print("=" * 74)
    print(f"  FILE: {path.name}" + (f"   [decimals: {eng.decimal_tokens}]" if eng.decimal_tokens else ""))
    print("=" * 74)

    # Root-level commutative comparison across all N participants (ZERO subtraction!)
    root_by_th = eng.measure(1, axes=["thinker"])
    root_means = {k: c.mean for k, c in root_by_th.items() if c.mean is not None}
    root_eq = all_equal(root_means.values())
    print(f"  Root N={len(thinkers)} participants ({thinkers}): equal={root_eq} | means={root_means}")

    # Check perpendicular 1-to-1 pools first so subgames don't mix activation pools into HP!
    exclude_pools = []
    if len(parties) >= 2 and "person" in thinkers:
        petri = eng.audit_pool_petri_net(seat="person", branch_axis="party", pool_axis="pool")
        if petri["is_perpendicular"]:
            exclude_pools = [p for p, info in petri["pool_roles"].items() if info["is_one_to_one"]]
        flux_str = ", ".join(f"{u}->{v}:{d['matched_flux']}" for (u, v), d in petri["edge_flux"].items())
        print(
            f"  Petri-Net Pools:  perpendicular={petri['is_perpendicular']} | "
            f"detector={petri['detector_used']} | cycles={petri['cycles']}"
            + (f" | fluxes=[{flux_str}]" if flux_str else "")
        )

    # Unified per-seat audit (loops over parties if nested, else whole node)
    slices = [{"party": p} for p in parties] if len(parties) >= 2 else [None]
    for ft in slices:
        prefix = f"  [{ft['party']:8s}] " if ft else "  "
        for seat in thinkers:
            res = eng.audit_seat(seat, filter_tags=ft, exclude_pools=exclude_pools)
            warn = " [WARNING: dissect deeper]" if res.get("warning_dissect_deeper") else ""
            fog = " [FOG]" if res.get("has_fog") else ""
            print(
                f"{prefix}Seat {seat:<7s} ({res['n_choices']} opts): {res['grade']:<26s}"
                f" | cross_parity={str(res['cross_participant_parity']):5s}"
                f" | drift_const={str(res['drift_constant']):5s}{fog}{warn}"
            )

    # Pure order dominance cycles (`mean_i > mean_j`, ZERO subtraction!)
    dom = eng.audit_dominance_cycles(exclude_pools=exclude_pools)
    if dom["adjacency"]:
        sample = f" (e.g. {dom['cycles'][0]})" if dom["cycles"] else ""
        print(f"  Order Dominance:  {len(dom['cycles'])} cycles via {dom['detector_used']}{sample}")


def main() -> None:
    tsv_dir = Path("tsv")
    files = sorted(tsv_dir.glob("*.tsv"))
    if not files:
        print(f"No .tsv files found in {tsv_dir.resolve()}")
        return
    print(f"Unified Subtraction-Free Monoid Audit across {len(files)} TSV files...\n")
    for f in files:
        audit_file(f)


if __name__ == "__main__":
    main()
'''

NEW_DIFF_ROWS = """| 11 | **Piccolo -> Goku** | Do not inject unmodeled outer rules into a local TSV audit | Goku invented external `Race-to-10` / `0-HP` rules not present in `J_BeastSwarmA.tsv` and reported DP exploits as if the TSV itself failed. | Strictly separate **local TSV truth** (evaluated ONLY under the TSV's own declared rules) from **wrapper-sensitivity warnings**. |
| 12 | **Piccolo -> Goku** | Extirpate non-commutative / non-associative subtraction (`A - B`) from core | Goku's `dissect_bimatrix` relied on `Delta = A - B`, locking auditing to `N = 2` and fracturing self-similarity across `N` options, parties, factions, seats, pools, and nested mechanics. | Replaced core with subtraction-free **Commutative Monoid `(M, +, 0)` + `all_equal` + order `>`** (`monoid_v14.py`). Scales identically to any `N >= 1`; `A - B` matrix tools remain strictly optional add-ons. |
"""


def main() -> None:
    Path("monoid_v14.py").write_text(MONOID_V14, encoding="utf-8")
    Path("test_monoid_v14.py").write_text(TEST_MONOID, encoding="utf-8")
    Path("audit_tsv_suite.py").write_text(AUDIT_TSV_SUITE_UNIFIED, encoding="utf-8")

    diff_path = Path("SPARRING_DIFF.md")
    if diff_path.exists():
        txt = diff_path.read_text(encoding="utf-8")
        if "| 12 |" not in txt:
            diff_path.write_text(txt.rstrip() + "\n" + NEW_DIFF_ROWS, encoding="utf-8")

    print("=== Running ALL v14 + v14.1 unit tests ===")
    r1 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"])
    if r1.returncode != 0:
        sys.exit(r1.returncode)

    print("\n=== Running Unified Subtraction-Free Audit on ./tsv/ ===")
    r2 = subprocess.run([sys.executable, "audit_tsv_suite.py"])
    sys.exit(r2.returncode)


if __name__ == "__main__":
    main()