"""Exact-Rational Lazy Streaming Monoid & Rank-k OLAP Roll-up (v14)."""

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
