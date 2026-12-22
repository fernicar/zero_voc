"""Upgrade zero_voc to v14.3: Tarjan SCC, bounded Johnson's, infinite Monomial TSVs,
Z3_Haar27.tsv, Didactic Obfuscation Grader, O_Fusion cleanup, and SYSTEM_PROMPT_v14.3.md.
"""

from __future__ import annotations

import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

MONOID_V14_3 = r'''"""Subtraction-Free Commutative Monoid Engine (zero_voc v14.3).

Extirpates subtraction (A - B) from the core evaluator.
Adds iterative O(V+E) Tarjan SCC, bounded Johnson's (1975) simple-cycle finder,
directed thinker->defender edges (for single-row positive transfer TSVs like 2B),
and exact symbolic Monomial-Basis verification for infinite continuous spaces [0,1]^d.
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
    vals = list(values)
    return len(vals) <= 1 or all(v == vals[0] for v in vals[1:])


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
    """O(1)-memory Floyd's Tortoise & Hare — exact on out-degree <= 1 graphs."""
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


def tarjan_scc(adjacency: Dict[str, set]) -> List[List[str]]:
    """Iterative O(V + E) Tarjan Strongly Connected Components."""
    nodes = set(adjacency.keys())
    for tgts in adjacency.values():
        nodes.update(tgts)
    idx_counter = [0]
    index: Dict[str, int] = {}
    lowlink: Dict[str, int] = {}
    stack: List[str] = []
    on_stack: set = set()
    sccs: List[List[str]] = []

    for start in sorted(nodes):
        if start in index:
            continue
        call_stack = [(start, iter(sorted(adjacency.get(start, ()))), True)]
        while call_stack:
            v, it, entering = call_stack[-1]
            if entering:
                index[v] = lowlink[v] = idx_counter[0]
                idx_counter[0] += 1
                stack.append(v)
                on_stack.add(v)
                call_stack[-1] = (v, it, False)
            try:
                w = next(it)
                if w not in index:
                    call_stack.append((w, iter(sorted(adjacency.get(w, ()))), True))
                elif w in on_stack and index[w] < lowlink[v]:
                    lowlink[v] = index[w]
            except StopIteration:
                call_stack.pop()
                if lowlink[v] == index[v]:
                    comp: List[str] = []
                    while True:
                        w = stack.pop()
                        on_stack.discard(w)
                        comp.append(w)
                        if w == v:
                            break
                    sccs.append(sorted(comp))
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[v] < lowlink[parent]:
                        lowlink[parent] = lowlink[v]
    return sccs


def bounded_johnson_cycles(adjacency: Dict[str, set], max_cycles: int = 100) -> Tuple[List[List[str]], bool]:
    """Johnson's (1975) simple-cycle finder with blocked-set pruning & cap.

    Returns (cycles, truncated_bool) so dense 27+ node tournaments never hang.
    """
    cycles: List[List[str]] = []
    truncated = False
    nodes = sorted(adjacency.keys())

    for idx_s, s in enumerate(nodes):
        if len(cycles) >= max_cycles:
            truncated = True
            break
        sub = {u: [v for v in sorted(adjacency.get(u, ())) if v >= s and v in adjacency] for u in nodes[idx_s:]}
        blocked: set = set()
        B: Dict[str, set] = defaultdict(set)
        stack: List[str] = []

        def unblock(u: str) -> None:
            stk = [u]
            while stk:
                cur = stk.pop()
                if cur in blocked:
                    blocked.discard(cur)
                    stk.extend(B[cur])
                    B[cur].clear()

        def circuit(v: str) -> bool:
            nonlocal truncated
            if len(cycles) >= max_cycles:
                truncated = True
                return False
            found = False
            stack.append(v)
            blocked.add(v)
            for w in sub.get(v, ()):
                if len(cycles) >= max_cycles:
                    truncated = True
                    break
                if w == s:
                    cycles.append(list(stack))
                    found = True
                elif w not in blocked:
                    if circuit(w):
                        found = True
            if found:
                unblock(v)
            else:
                for w in sub.get(v, ()):
                    B[w].add(v)
            stack.pop()
            return found

        circuit(s)
    return cycles, truncated


class MonoidEngine:
    """Unified, self-similar, subtraction-free evaluator for discrete AND infinite monomial TSVs."""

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
        if "randomizer_contract" in eng.meta and randomizer_contract == "UNSPECIFIED":
            eng.randomizer_contract = eng.meta["randomizer_contract"]
        return eng

    @property
    def is_monomial_basis(self) -> bool:
        return "basis" in self.meta and "monomial" in self.meta["basis"].lower()

    def audit_monomial_basis(self, monomial_axis: str = "v1_monomial") -> Dict[str, Any]:
        """Exact symbolic proof of zero-voc over uncountably infinite [0,1]^d spaces.

        Each TSV row carries monomial coeff * [scale: 1/prod(e_opp + 1)].
        Grouping by `v1_monomial` and folding with `+` proves E[P(v1, V2)] == C
        for ALL v1 in [0,1]^d iff every non-zero exponent tuple sums identically to 0.
        """
        sums: Dict[str, Fraction] = self.measure(1, axes=[monomial_axis], collapse=COLLAPSE_SUM)
        const_val = Fraction(0, 1)
        non_const: Dict[str, Fraction] = {}
        for mono, total in sums.items():
            # Constant tuple looks like "(0,0)" or "(0,0,0)"
            digits = [d.strip() for d in mono.strip("()").split(",") if d.strip()]
            if digits and all(d == "0" for d in digits):
                const_val += total
            else:
                non_const[mono] = total
        zero_voc = all(v == Fraction(0, 1) for v in non_const.values())
        return {
            "scope": self.scope,
            "basis": self.meta.get("basis", "monomial"),
            "provisional": True,
            "randomizer_contract": self.randomizer_contract,
            "zero_voc": zero_voc,
            "constant_c": const_val,
            "n_monomial_rows": len(self.records),
            "n_v1_groups": len(sums),
            "nonzero_violations": {k: v for k, v in non_const.items() if v != 0},
        }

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
        ex = set(exclude_pools or ())
        recs = [r for r in self._matching(filter_tags) if r["tags"].get("pool") not in ex]
        by_inter: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for idx, r in enumerate(recs):
            by_inter[r["tags"].get(interaction_axis, f"__row_{idx}")].append(r)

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
            c_mean_ok = all_equal(part_means.values())
            cross_mean_all_ok = cross_mean_all_ok and c_mean_ok
            if c_mean_ok and part_means:
                common_means.append(next(iter(part_means.values())))
            if seat in by_part:
                own_cells[ch] = by_part[seat]
            per_choice[ch] = {"participant_means": part_means, "cross_mean_parity": c_mean_ok}

        own_means = {ch: c.mean for ch, c in own_cells.items()}
        own_pmfs = {ch: c.pmf for ch, c in own_cells.items()}
        own_mean_eq = all_equal(own_means.values())
        own_pmf_eq = all_equal(own_pmfs.values())
        drift_constant = cross_mean_all_ok and all_equal(common_means)

        if cross_mean_all_ok and own_pmf_eq and drift_constant:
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
            "grade": grade, "has_fog": has_fog, "n_choices": len(choice_inters),
            "own_means": own_means, "own_mean_equal": own_mean_eq, "own_pmf_equal": own_pmf_eq,
            "cross_participant_parity": cross_mean_all_ok, "drift_constant": drift_constant,
            "common_slice_means": common_means, "per_choice": per_choice,
        }

    def audit_dominance_cycles(
        self,
        participant_axis: str = "thinker",
        choice_axis: str = "option",
        interaction_axis: str = "interaction",
        filter_tags: Optional[Dict[str, str]] = None,
        exclude_pools: Optional[Sequence[str]] = None,
        max_cycles: int = 100,
    ) -> Dict[str, Any]:
        """Pure-order N-participant dominance + O(V+E) Tarjan SCC + bounded Johnson's."""
        ex = set(exclude_pools or ())
        recs = [r for r in self._matching(filter_tags) if r["outcome"] is not None and r["tags"].get("pool") not in ex]
        by_inter: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for idx, r in enumerate(recs):
            by_inter[r["tags"].get(interaction_axis, f"__row_{idx}")].append(r)

        profile_cells: Dict[Tuple[Tuple[str, str], ...], Dict[str, CommutativeCell]] = defaultdict(lambda: defaultdict(CommutativeCell))
        directed_macro: Dict[str, set] = {}

        for group in by_inter.values():
            inter_part_opt: Dict[str, str] = {}
            inter_part_sum: Dict[str, Fraction] = {}
            for r in group:
                p, o = r["tags"].get(participant_axis), r["tags"].get(choice_axis)
                if p is not None and o is not None:
                    inter_part_opt[p] = o
                    inter_part_sum[p] = inter_part_sum.get(p, Fraction(0, 1)) + r["outcome"]
                # Single-row directed positive transfer support (e.g., J_3S_Cycle2B)
                if "defender" in r["tags"] and p is not None and r["outcome"] > 0 and p != r["tags"]["defender"]:
                    directed_macro.setdefault(p, set()).add(r["tags"]["defender"])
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

        # Fallback to macro directed thinker->defender graph when rows are single-row positive transfers
        if not adj and directed_macro:
            adj = directed_macro

        sccs = tarjan_scc(adj) if adj else []
        nontrivial_sccs = [c for c in sccs if len(c) >= 2]
        max_scc = max((len(c) for c in nontrivial_sccs), default=0)
        max_out = max((len(v) for v in adj.values()), default=0)

        if max_out <= 1 and adj:
            cyc = detect_cycle_floyd({k: next(iter(v)) for k, v in adj.items() if v})
            cycles, truncated, engine = ([cyc] if cyc else []), False, "floyd_o1"
        elif adj:
            cycles, truncated = bounded_johnson_cycles(adj, max_cycles=max_cycles)
            engine = "johnson_bounded" if truncated else "johnson_exact"
        else:
            cycles, truncated, engine = [], False, "none"

        return {
            "adjacency": {k: sorted(v) for k, v in sorted(adj.items())},
            "max_out_degree": max_out,
            "sccs": nontrivial_sccs,
            "max_scc_size": max_scc,
            "detector_used": engine,
            "cycles": cycles,
            "cycles_truncated": truncated,
        }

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
            cycles, _ = bounded_johnson_cycles(adj, max_cycles=100)
            engine = "johnson"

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

AUDIT_SUITE_V14_3 = r'''"""Unified Shape, Disguise, & Didactic Obfuscation Grader for ./tsv/*.tsv (v14.3)."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Tuple

from monoid_v14 import MonoidEngine, all_equal


def _obfuscation_tier(score: int, exploitable: bool) -> str:
    if exploitable:
        return "TRAP"
    if score <= 1:
        return f"L0-Transparent({score})"
    if score <= 3:
        return f"L1-Intro({score})"
    if score <= 5:
        return f"L2-Mid({score})"
    if score <= 8:
        return f"L3-Advanced({score})"
    return f"L4-Boss({score})"


def audit_file(path: Path) -> Tuple[int, str]:
    text = path.read_text(encoding="utf-8")
    eng = MonoidEngine.from_tsv(text, scope=path.stem)

    # Infinite-option continuous Monomial-Basis TSV
    if eng.is_monomial_basis:
        mres = eng.audit_monomial_basis()
        verdict = "ZERO-VOC (Infinite Continuous)" if mres["zero_voc"] else "EXPLOITABLE (Non-Zero-VoC)"
        shape = f"Continuous Polynomial {mres['basis']} ({mres['n_monomial_rows']} monomials, C={mres['constant_c']})"
        disguises = ["INFINITE-ACTION-SPACE", "EXACT-SYMBOLIC-INTEGRAL"]
        score = (6 + (3 if mres["n_monomial_rows"] >= 10 else 1)) if mres["zero_voc"] else 0
        tier = _obfuscation_tier(score, not mres["zero_voc"])
        print(f"{path.name:<28s} | {tier:<18s} | {verdict:<30s} | {shape}")
        print(f"{'':28s} | Disguises: " + " ".join(f"[{d}]" for d in disguises))
        return score, path.name

    thinkers = eng.distinct_values("thinker")
    parties = eng.distinct_values("party")
    petri = None
    exclude_pools: List[str] = []
    if len(parties) >= 2 and "person" in thinkers:
        petri = eng.audit_pool_petri_net(seat="person", branch_axis="party", pool_axis="pool")
        if petri["is_perpendicular"]:
            exclude_pools = [p for p, info in petri["pool_roles"].items() if info["is_one_to_one"]]

    if len(parties) >= 2:
        seat_reports: Dict[str, dict] = {}
        for s in thinkers:
            sub_reps = [eng.audit_seat(s, filter_tags={"party": p}, exclude_pools=exclude_pools) for p in parties]
            all_cp = all(r["cross_participant_parity"] for r in sub_reps)
            all_dc = all(r["drift_constant"] for r in sub_reps)
            grade = "CROSS_PARITY_VARYING_DRIFT" if (all_cp and not all_dc) else ("MEAN_EQUALIZING_ONLY" if all_cp else "NON_EQUALIZING")
            seat_reports[s] = {
                "grade": grade, "n_choices": sum(r["n_choices"] for r in sub_reps),
                "cross_participant_parity": all_cp, "drift_constant": all_dc,
                "has_fog": any(r["has_fog"] for r in sub_reps),
            }
    else:
        seat_reports = {s: eng.audit_seat(s, exclude_pools=exclude_pools) for s in thinkers}

    dom = eng.audit_dominance_cycles(exclude_pools=exclude_pools, max_cycles=100)

    zv_seats = [s for s, r in seat_reports.items() if r["grade"] in ("ORBIT_INVARIANT", "MEAN_EQUALIZING_ONLY", "CROSS_PARITY_VARYING_DRIFT")]
    degen_seats = [s for s, r in seat_reports.items() if r["grade"] == "DEGENERATE"]
    fraud_seats = [s for s, r in seat_reports.items() if r["grade"] == "OWN_LEDGER_EQUALIZING_ONLY"]

    exploitable = False
    if len(degen_seats) == len(seat_reports) and degen_seats:
        verdict = "ZERO-VOC (Trivial 1-Action)"
    elif len(zv_seats) == len(seat_reports) and zv_seats:
        verdict = "ZERO-VOC (All Seats)" if len(thinkers) >= 2 else "ZERO-VOC (1-Seat)"
    elif zv_seats:
        verdict = f"ZERO-VOC (One-Sided: {', '.join(zv_seats)})"
    else:
        verdict = "EXPLOITABLE (Non-Zero-VoC)"
        exploitable = True

    n_cyc = len(dom["cycles"])
    cyc_lbl = f"{n_cyc}+" if dom["cycles_truncated"] else str(n_cyc)
    scc = dom["max_scc_size"]
    n_opts = [seat_reports[s]["n_choices"] for s in thinkers if s in seat_reports]
    max_opt = max(n_opts, default=0)

    if exploitable:
        shape = "Broken Symmetry / Exploitable Payoffs"
    elif len(degen_seats) == len(seat_reports):
        shape = "Trivial Constant (1-Action)"
    elif len(parties) >= 2:
        shape = f"Nested Extensive-Form Hub ({len(parties)} subgames, SCC={scc})"
    elif len(thinkers) == 1:
        shape = f"Symmetric Fair Lottery ({n_opts[0]} choices)"
    elif n_cyc == 0:
        shape = f"Zero-Dominance / Hub ({'x'.join(map(str, n_opts))})"
    elif len(set(n_opts)) > 1:
        shape = f"Asymmetric Equalizing ({'x'.join(map(str, n_opts))}, SCC={scc}, {cyc_lbl} cyc via {dom['detector_used']})"
    else:
        sample_len = len(dom["cycles"][0])
        if dom["detector_used"] == "floyd_o1" and sample_len % 2 == 1:
            shape = f"Odd Cyclic Tournament ({n_opts[0]}x{n_opts[0]}, {sample_len}-cyc via floyd_o1)"
        elif dom["detector_used"] == "floyd_o1":
            shape = f"Paired Cycle ({n_opts[0]}x{n_opts[0]}, {sample_len}-cyc via floyd_o1)"
        elif n_cyc == 5 and n_opts[0] == 3:
            shape = "Bipartite Matching (3x3, SCC=6, 5 cyc)"
        else:
            shape = f"Multi-Degree Cyclic Tournament ({n_opts[0]}x{n_opts[0]}, SCC={scc}, {cyc_lbl} cyc via {dom['detector_used']})"

    disguises: List[str] = []
    score = 0
    if not exploitable:
        if max_opt >= 12:
            score += 3
        elif max_opt >= 5:
            score += 2
        elif max_opt >= 3:
            score += 1
        if scc >= 5 or dom["max_out_degree"] >= 2:
            score += 2
        elif n_cyc >= 1:
            score += 1
        if len(parties) >= 2 or len(set(n_opts)) > 1 or len(thinkers) >= 3:
            score += 2

    if fraud_seats:
        disguises.append("SUM-LENS-FRAUD")
    if zv_seats and all(seat_reports[s]["grade"] == "ORBIT_INVARIANT" for s in zv_seats):
        disguises.append("ZERO-CAVEAT-ORBIT")
        if scc >= 5:
            score += 2
    if any(seat_reports[s]["grade"] == "MEAN_EQUALIZING_ONLY" for s in zv_seats):
        disguises.append("UNEQUAL-SPREAD")
        score += 2
    if any(not seat_reports[s]["drift_constant"] for s in zv_seats):
        disguises.append("VARYING-MUTUAL-DRIFT")
        score += 2
    root_means = [c.mean for c in eng.measure(1, axes=["thinker"]).values() if c.mean is not None]
    if zv_seats and root_means and all_equal(root_means) and root_means[0] != Fraction(0, 1):
        disguises.append(f"SHARED-OFFSET({root_means[0]})")
        score += 1
    if any(r.get("has_fog") for r in seat_reports.values()):
        disguises.append("FOG-OR-PHANTOM")
        score += 1
    if petri and petri["is_perpendicular"]:
        fluxes = ", ".join(f"{u}->{v}:{d['matched_flux']}" for (u, v), d in petri["edge_flux"].items())
        disguises.append(f"PERPENDICULAR-POOL-CYCLE({fluxes})")
        score += 3
    if eng.distinct_values("coset"):
        disguises.append("HIDDEN-3WAY-COSETS")
        score += 2
    if eng.decimal_tokens:
        disguises.append("DECIMAL-PRECISION-RISK")

    tier = _obfuscation_tier(score, exploitable)
    tag_str = " ".join(f"[{d}]" for d in disguises) if disguises else "[NONE]"
    print(f"{path.name:<28s} | {tier:<18s} | {verdict:<30s} | {shape}")
    print(f"{'':28s} | Disguises: {tag_str}")
    return score, path.name


def main() -> None:
    tsv_dir = Path("tsv")
    files = sorted(tsv_dir.glob("*.tsv"))
    print(f"=== zero_voc v14.3 Shape, Disguise & Didactic Obfuscation Grader ({len(files)} files) ===\n")
    scored = [audit_file(f) for f in files]
    print("\n--- Top 5 Highest Didactic Obfuscation ---")
    for sc, nm in sorted(scored, reverse=True)[:5]:
        print(f"  score={sc:2d}  {nm}")
    print("--- Lowest Non-Trap Exercises (Candidates to Upgrade/Replace) ---")
    for sc, nm in sorted((s, n) for s, n in scored if s > 0)[:6]:
        print(f"  score={sc:2d}  {nm}")


if __name__ == "__main__":
    main()
'''

SYSTEM_PROMPT_V14_3 = r'''# System Context: `zero_voc` (v14.3) — Exact-Rational Decision Invariance Engine

## 1. Repository & Operating Mode
- **Live Repo:** `https://github.com/fernicar/zero_voc` (local VS Code + Python 3 stdlib, zero external dependencies: `int` and `fractions.Fraction` only).
- **Language Policy:** Communicate strictly in **standard mathematics, game theory, formal methods, and computer science terminology** (no legacy v12 custom jargon). Be concise, rigorous, and willing to challenge weak designs directly ("sparring mode").
- **Epistemic Discipline:** Separate every claim cleanly into **`[THEOREM]`** (proven in exact Z/Q or Lean 4), **`[BOLD CONJECTURE]`** (falsifiable empirical/behavioral hypothesis), and **`[OPEN GAP]`** (explicit engineering to-do item).

## 2. Two-Part Thesis
1. **`[THEOREM]` (Formal Sandbox):** Construct richly embellished, exact-rational (Z/Q) decision spaces `(S, K, mu)` where every analytical tool in a declared distinguisher class `D` (expectation, variance, LP/minimax, exact DP under symmetric knockout rules, MCTS/RL) provably yields **Zero Value of Computation (`VoC = 0`)** under explicit node-scope, randomizer-model, and group-invariance contracts.
2. **`[BOLD CONJECTURE]` (Actual World):** Because real-world deliberation carries positive metabolic/compute cost (`c > 0`), transparent, progressively obfuscated `VoC = 0` sandboxes surface hidden consequences into Common Knowledge (Aumann 1976), diagnose stopping failures (illusion of control / apophenia / superstitious conditioning — Langer 1975; Skinner 1948) vs. normative optimal stopping (insight or functional boredom — Kurzban et al. 2013; Schmidhuber 2010), and train transferable `HALT` habits against predatory zero-leverage systems.

## 3. Non-Regression Rules (All 13 Verified Guardrails — NEVER Violate)
1. **Continuous Equilibria:** Never invoke Nash (1950) on infinite spaces; use direct deviation proofs or **Glicksberg (1952)**.
2. **Extirpate Subtraction (`A - B`) From Core Evaluator:** Core MUST use a **Commutative Monoid `(M, +, 0)` (`CommutativeCell`, no `__sub__`) + symmetric `all_equal` + pure order `>`** scaling uniformly to any `N >= 1`. Keep `A - B` matrix rank/Gram tools (`audit_v14.py`) strictly as optional 2-player add-ons.
3. **Lazy Uncollapsed Measure + Pluggable Collapse:** Hold uncollapsed `CommutativeCell` sufficient statistics in `O(unique_states)` RAM and defer collapse to pluggable functionals (`COLLAPSE_SUM`, `COLLAPSE_MEAN`, `COLLAPSE_PMF`, custom). Supports uneven counts and ragged list lengths (`3, 2, N`).
4. **Exact Z/Q Only:** Zero IEEE 754 floats, zero `.limit_denominator()`, zero `sin`/`cos`/`atan2`/`sqrt` in exact kernels. Flag raw decimal tokens.
5. **Seat-Level Orbit Invariance:** For a seat, `ORBIT_INVARIANT` requires `cross_participant_parity AND own_pmf_equal AND drift_constant` (do NOT require `person`'s PMF to equal `RNG`'s negated PMF).
6. **No Unmodeled Outer Rules in Local TSV Audits:** Audit strictly what is declared inside the TSV; report `MEAN_EQUALIZING_ONLY` / `VARYING-MUTUAL-DRIFT` only as wrapper-sensitivity tags.
7. **Open-World Defeasible Certificates:** Tag every certificate `(scope, seat, randomizer_contract, provisional=True)`. Local `ORBIT_INVARIANT` is NOT closed under parent-wrapping (`audit_supergame`: Outside Option dominance & Variance Downgrade).
8. **Explicit Randomizer Contracts & Channel Independence:** Declare `HYPERGEOMETRIC_DIDACTIC` / `PRNG_BLACKBOX` / `IID_CSPRNG`; use exact `Fraction` `P(A,B) == P(A)*P(B)` (`d6 = d2 x d3`) for channel independence.
9. **Interaction-Averaged Pure-Order Dominance:** Never check raw `leaf > 0` (fooled by per-cell offsets). Average multi-clash profiles via `+`, compare `mean_i > mean_j`, and support directed `thinker -> defender` edges on single-row positive transfer TSVs (`J_3S_Cycle2B`).
10. **Unit-Safe Branch Petri-Net Incidence:** Isolate `thinker`, sum per `(party, pool)` (never mix incompatible pools via `gain / total_gain`) -> exact `4, 4, 4` on `N_ThreeParties`.
11. **Graph Cycle Complexity:** Floyd's Tortoise & Hare strictly for `max_out_degree <= 1`; otherwise **O(V + E) iterative Tarjan SCC** + **bounded Johnson's Algorithm** (`max_cycles=100`).
12. **Infinite Continuous Spaces in TSV:** Encode continuous polynomial kernels on `[0,1]^d` as finite **Monomial-Basis TSVs** (`coeff`, `[scale: 1/prod(e_opp+1)]`, `"v1_monomial"`), proving exact `zero-voc` over uncountably many points inside `MonoidEngine`.
13. **Shape, Disguise & Didactic Obfuscation Output:** Report `EXPLOITABLE` vs `ZERO-VOC` + standard Shape Name + Disguise tags + Didactic Obfuscation Tier (`L0–L4`).

## 4. Repo Inventory (`D:\zero_voc`, v14.3)
- `monoid_v14.py` — Subtraction-free `MonoidEngine` (Tarjan SCC, bounded Johnson's, directed transfers, monomial-basis continuous auditor, unit-safe Petri-net).
- `audit_tsv_suite.py` — Unified 42-file Shape, Disguise, & Didactic Obfuscation Grader (`L0–L4`).
- `kernels_v14.py` — Pure-integer `Z3CubedHaarKernel` (Q-rank 26 + 3-cosets), 3-line `IntegerSlider3DKernel`, `SiphonMinKernel`, `Asymmetric3SCirculation`.
- `stream_v14.py`, `audit_v14.py` — Optional 2-player `Sigma/Delta` rank/Gram add-ons, `audit_supergame`, `audit_channel_independence`.
- `test_v14.py`, `test_monoid_v14.py` — Exact-rational stdlib `unittest` suite.
- `tsv/` — 42 TSVs including `A–P`, `T_*`, `J_3S_Discrete2A`, `J_3S_Cycle2B`, `J_3S_Continuous3A_Poly`, `J_3S_Continuous3B_Poly`, `Z3_Haar27`.

## 5. Immediate Next-Session Mission
1. Review the `L0–L4` Didactic Obfuscation Grades across all 42 TSVs; replace/upgrade weak exercises (starting with `K_Chain` and `L_Hub`).
2. Inspect `H_ParallelCoupled.tsv` (zero-dominance null core).
3. Advance open targets: Space Combat Sim Turn 1 (`Z3CubedHaarKernel` + 3-cosets + food-chain economy), Lean 4 proofs, and multi-pool `first-to-0` knockout theorem.
'''


def build_3a_monomial_tsv() -> str:
    terms = [(4, (0, 1), (1, 0)), (-2, (0, 1), (0, 0)), (-4, (1, 0), (0, 1)), (2, (1, 0), (0, 0)), (-2, (0, 0), (1, 0)), (2, (0, 0), (0, 1))]
    lines = [
        "' tier: J_3S_Continuous3A_Poly",
        "' basis: monomial_box([0,1]^2)",
        "' description: Infinite-option continuous 2-slider symplectic kernel on [0,1]^2 — 6 exact monomials",
        "' randomizer_contract: IID_CSPRNG_LEBESGUE",
        "'consequence\tmod\t\"interaction\"\t\"v1_monomial\"\t\"v2_monomial\"",
    ]
    for idx, (coeff, e1, e2) in enumerate(terms, start=1):
        denom = (e2[0] + 1) * (e2[1] + 1)
        lines.append(f'{coeff}\t[scale:1/{denom}]\t"interaction":"{idx}"\t"v1_monomial":"({e1[0]},{e1[1]})"\t"v2_monomial":"({e2[0]},{e2[1]})"')
    return "\n".join(lines) + "\n"


def build_3b_monomial_tsv() -> str:
    def p_add(p, q):
        out = defaultdict(lambda: Fraction(0, 1), p)
        for k, v in q.items():
            out[k] += v
            if out[k] == 0:
                del out[k]
        return dict(out)
    def p_mul(p, q):
        out = defaultdict(lambda: Fraction(0, 1))
        for k1, v1 in p.items():
            for k2, v2 in q.items():
                out[tuple(x + y for x, y in zip(k1, k2))] += v1 * v2
        return {k: v for k, v in out.items() if v != 0}
    def p_sc(p, s):
        s = Fraction(s)
        return {k: v * s for k, v in p.items() if v * s != 0}
    def var(i):
        e = [0] * 6; e[i] = 1
        return {tuple(e): Fraction(1, 1)}
    def const(c):
        return {(0, 0, 0, 0, 0, 0): Fraction(c)} if c != 0 else {}
    def sub(p, q): return p_add(p, p_sc(q, -1))
    def add(*ps):
        r = {}
        for p in ps: r = p_add(r, p)
        return r

    a1, b1, c1, a2, b2, c2 = (var(i) for i in range(6))
    C = add(sub(p_mul(a1, b2), p_mul(b1, a2)), sub(p_mul(b1, c2), p_mul(c1, b2)), sub(p_mul(c1, a2), p_mul(a1, c2)))
    D = sub(p_sc(add(p_mul(a1, a2), p_mul(b1, b2), p_mul(c1, c2)), 3), p_mul(add(a1, b1, c1), add(a2, b2, c2)))
    P = p_sc(p_mul(C, sub(const(2), D)), Fraction(1, 3))

    lines = [
        "' tier: J_3S_Continuous3B_Poly",
        "' basis: monomial_box([0,1]^3)",
        "' description: Infinite-option continuous 3S kernel P(v1,v2)=C*(2-D)/3 on [0,1]^3 — 30 exact monomials",
        "' randomizer_contract: IID_CSPRNG_LEBESGUE",
        "'consequence\tmod\t\"interaction\"\t\"v1_monomial\"\t\"v2_monomial\"",
    ]
    for idx, (exps, coeff) in enumerate(sorted(P.items()), start=1):
        ea1, eb1, ec1, ea2, eb2, ec2 = exps
        denom = (ea2 + 1) * (eb2 + 1) * (ec2 + 1)
        lines.append(f'{coeff}\t[scale:1/{denom}]\t"interaction":"{idx}"\t"v1_monomial":"({ea1},{eb1},{ec1})"\t"v2_monomial":"({ea2},{eb2},{ec2})"')
    return "\n".join(lines) + "\n"


def build_z3_haar_tsv() -> str:
    def sgn3(a: int) -> int:
        r = a % 3
        return 0 if r == 0 else (1 if r == 1 else -1)
    actions = [(w, s, m) for w in range(3) for s in range(3) for m in range(3)]
    lines = [
        "' tier: Z3_Haar27",
        "' description: 27-action transitive Z_3^3 Haar kernel (Q-rank 26, zero-caveat DP=0.5, dual-HP damage 2..25, 3 hidden cosets)",
        "' participants: person, RNG",
        "' randomizer_contract: IID_CSPRNG",
        "' num_interactions: 729",
        "'consequence\tmod\t\"interaction\"\t\"thinker\"\t\"pool\"\t\"option\"\t\"vs\"\t\"coset\"",
    ]
    idx = 0
    for x in actions:
        for y in actions:
            idx += 1
            dw, ds, dm = (x[0] - y[0]) % 3, (x[1] - y[1]) % 3, (x[2] - y[2]) % 3
            sw, ss, sm = sgn3(dw), sgn3(ds), sgn3(dm)
            k = (6 + 2 * (ds != 0)) * sw + (4 + 2 * (dm != 0)) * ss + (2 + (dw != 0)) * sm + 2 * sw * ss * sm
            b = 2 + 2 * (dw != 0) + (ds != 0) + (dm != 0)
            d_xy, d_yx = b + max(0, k), b + max(0, -k)
            ox, oy = f"{x[0]}{x[1]}{x[2]}", f"{y[0]}{y[1]}{y[2]}"
            cx, cy = sum(x) % 3, sum(y) % 3
            lines.append(f'{d_xy}\t\t"interaction":"{idx}"\t"thinker":"person"\t"pool":"HP"\t"option":"{ox}"\t"vs":"{oy}"\t"coset":"{cx}"')
            lines.append(f'{d_yx}\t\t"interaction":"{idx}"\t"thinker":"RNG"\t"pool":"HP"\t"option":"{oy}"\t"vs":"{ox}"\t"coset":"{cy}"')
    return "\n".join(lines) + "\n"


ROW_13 = "| 13 | **Joint (v14.3)** | Dense cycle speed & infinite continuous TSVs | Unbounded min-rooted DFS hangs on 27-node tournaments; finite TSVs seemed unable to prove infinite continuous spaces. | Added iterative O(V+E) **Tarjan SCC** + **bounded Johnson's** (`max_cycles=100`), directed `thinker->defender` edges for 2B, **Monomial-Basis TSVs** (`3A`: 6 rows, `3B`: 30 rows) proving exact continuous `zero-voc` inside `MonoidEngine`, and `L0–L4` Didactic Obfuscation Grading. |\n"


def main() -> None:
    Path("monoid_v14.py").write_text(MONOID_V14_3, encoding="utf-8")
    Path("audit_tsv_suite.py").write_text(AUDIT_SUITE_V14_3, encoding="utf-8")
    Path("SYSTEM_PROMPT_v14.3.md").write_text(SYSTEM_PROMPT_V14_3, encoding="utf-8")

    tsv_dir = Path("tsv")
    tsv_dir.mkdir(exist_ok=True)
    (tsv_dir / "J_3S_Continuous3A_Poly.tsv").write_text(build_3a_monomial_tsv(), encoding="utf-8")
    (tsv_dir / "J_3S_Continuous3B_Poly.tsv").write_text(build_3b_monomial_tsv(), encoding="utf-8")
    (tsv_dir / "Z3_Haar27.tsv").write_text(build_z3_haar_tsv(), encoding="utf-8")

    # Safely clean stray unquoted FILE: line from O_Fusion.tsv if present
    of_path = tsv_dir / "O_Fusion.tsv"
    if of_path.exists():
        orig_lines = of_path.read_text(encoding="utf-8").splitlines()
        cleaned = [ln for ln in orig_lines if not ln.lstrip("\ufeff").startswith("FILE:")]
        if len(cleaned) != len(orig_lines):
            of_path.write_text("\n".join(cleaned) + "\n", encoding="utf-8")
            print("Cleaned stray unquoted FILE: header line from tsv/O_Fusion.tsv.")

    diff_path = Path("SPARRING_DIFF.md")
    if diff_path.exists():
        txt = diff_path.read_text(encoding="utf-8")
        if "| 13 |" not in txt:
            diff_path.write_text(txt.rstrip() + "\n" + ROW_13, encoding="utf-8")

    print("=== Running ALL unit tests ===")
    r1 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"])
    if r1.returncode != 0:
        sys.exit(r1.returncode)
    print()
    r2 = subprocess.run([sys.executable, "audit_tsv_suite.py"])
    sys.exit(r2.returncode)


if __name__ == "__main__":
    main()