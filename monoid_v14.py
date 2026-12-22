"""Subtraction-Free Commutative Monoid Engine (zero_voc v14.3).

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
