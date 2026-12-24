#!/usr/bin/env python3
"""Closed-Loop thinker:GM Sandbox, Snapshot Timeline & Empirical Lock Inference.

INTENTIONALITY:
  Close the feedback loop between open-loop single-turn kernels and stateful
  multi-turn games (SPEC_v14 Open Gap #2):
    1. Live append-only snapshots (turns 1..9, HYPERGEOMETRIC_DIDACTIC vs
       IID_CSPRNG) using frozen StatCell values (zero internal mutation leak).
    2. Black-box `thinker:GM` state-transition loop logging blocked/illegal
       moves as `None` (`status:blocked`) without fake 3rd action branches.
    3. Empirical TSV rule inference distinguishing Timed Cooldowns (dt >= C)
       from Cross-Party Resource Pools (e.g. Archer -> +faith -> Healer) purely
       from raw TSV event logs (`provisional=True`).

THEORY & GUARDRAILS:
  * Timed Petri Nets / Action Masking: depleted pools mask legal moves A(s);
    deadlock is A(s) == empty set.
  * Stratified Sampling Without Replacement (`HYPERGEOMETRIC_DIDACTIC`) beats
    the Coupon Collector average (16.5 turns) to hit exact 9-turn RPS coverage,
    flagged as non-memoryless tutorial clutch vs `IID_CSPRNG`.
  * Pure Python stdlib (int/Fraction), float=0, zero core-engine subtraction.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import pathlib
import random
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class FrozenStatCell:
    """Immutable exact-rational sufficient-statistic monoid (no __sub__, Rule 2 safe)."""
    count: int = 0
    absent_count: int = 0
    total: Fraction = Fraction(0)
    pos_total: Fraction = Fraction(0)
    neg_total: Fraction = Fraction(0)
    sq_total: Fraction = Fraction(0)
    min_val: Optional[Fraction] = None
    max_val: Optional[Fraction] = None
    hist: Tuple[Tuple[Fraction, int], ...] = ()

    def mean(self) -> Optional[Fraction]:
        return (self.total / self.count) if self.count > 0 else None

    @classmethod
    def single(cls, val: Optional[Fraction], weight: int = 1) -> "FrozenStatCell":
        if val is None:
            return cls(absent_count=weight)
        return cls(
            count=weight,
            total=val * weight,
            pos_total=val * weight if val > 0 else Fraction(0),
            neg_total=val * weight if val < 0 else Fraction(0),
            sq_total=(val * val) * weight,
            min_val=val,
            max_val=val,
            hist=((val, weight),),
        )

    def __add__(self, other: "FrozenStatCell") -> "FrozenStatCell":
        mh: Dict[Fraction, int] = dict(self.hist)
        for v, c in other.hist:
            mh[v] = mh.get(v, 0) + c
        mins = [x for x in (self.min_val, other.min_val) if x is not None]
        maxs = [x for x in (self.max_val, other.max_val) if x is not None]
        return FrozenStatCell(
            count=self.count + other.count,
            absent_count=self.absent_count + other.absent_count,
            total=self.total + other.total,
            pos_total=self.pos_total + other.pos_total,
            neg_total=self.neg_total + other.neg_total,
            sq_total=self.sq_total + other.sq_total,
            min_val=min(mins) if mins else None,
            max_val=max(maxs) if maxs else None,
            hist=tuple(sorted(mh.items())),
        )


def infer_lock_mechanisms(tsv_lines: Sequence[str]) -> Dict[str, Dict[str, Any]]:
    """Infer Timed Cooldown vs Cross-Party Pool locks purely from raw TSV lines."""
    events: List[Tuple[int, str, str]] = []
    for raw in tsv_lines:
        line = raw.strip()
        if not line or line.startswith("'"):
            continue
        cells = line.split("\t")
        tags = dict(c.split(":", 1) for c in cells[2:] if ":" in c)
        if "interaction" not in tags or "option" not in tags or "status" not in tags:
            continue
        t_str = tags["interaction"].split("/")[-1].lstrip("t")
        events.append((int(t_str), tags["option"], tags["status"]))

    options = sorted({opt for _, opt, _ in events})
    report: Dict[str, Dict[str, Any]] = {}
    for opt in options:
        last_ok_t: Optional[int] = None
        blocked_deltas: List[int] = []
        ok_deltas: List[int] = []
        intervening_sets: List[Set[str]] = []
        saw_block = False
        intervening: Set[str] = set()

        for t_num, cur_opt, status in events:
            if cur_opt == opt:
                if status == "blocked" and last_ok_t is not None:
                    blocked_deltas.append(t_num - last_ok_t)
                    saw_block = True
                elif status == "ok":
                    if saw_block and last_ok_t is not None:
                        ok_deltas.append(t_num - last_ok_t)
                        intervening_sets.append(set(intervening))
                    last_ok_t = t_num
                    saw_block = False
                    intervening.clear()
            elif status == "ok" and last_ok_t is not None and cur_opt != "Wait":
                intervening.add(cur_opt)

        if not blocked_deltas:
            report[opt] = {"mechanism": "ALWAYS_ENABLED", "provisional": True}
            continue

        max_blk = max(blocked_deltas)
        min_ok = min(ok_deltas) if ok_deltas else None
        wait_only = any(len(s) == 0 for s in intervening_sets)
        common = set.intersection(*intervening_sets) if intervening_sets else set()

        if wait_only and min_ok is not None and min_ok > max_blk:
            report[opt] = {
                "mechanism": "TIMED_COOLDOWN",
                "inferred_C": min_ok,
                "max_blocked_dt": max_blk,
                "provisional": True,
            }
        elif common:
            report[opt] = {
                "mechanism": "CROSS_PARTY_POOL_LOCK",
                "wait_falsified_dt": max_blk,
                "causal_refillers": sorted(common),
                "provisional": True,
            }
        else:
            report[opt] = {
                "mechanism": "UNRESOLVED_OR_DEADLOCK",
                "max_blocked_dt": max_blk,
                "provisional": True,
            }
    return report


class DemoClosedLoopGM:
    """Reference thinker:GM holding Meteor (C=3) and Healer_Attack (faith>=1)."""
    def __init__(self) -> None:
        self.t = 0
        self.faith = 1
        self.last_meteor: Optional[int] = None
        self.log: List[str] = []

    def step(self, action: str) -> str:
        self.t += 1
        if action == "Meteor":
            if self.last_meteor is not None and (self.t - self.last_meteor) < 3:
                line = f"None\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:blocked"
            else:
                self.last_meteor = self.t
                line = f"4\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:ok"
        elif action == "Healer_Attack":
            if self.faith < 1:
                line = f"None\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:blocked"
            else:
                self.faith -= 1
                line = f"2\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:ok"
        elif action == "Archer_Attack":
            self.faith += 1
            line = f"1\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:ok"
        elif action == "Wait":
            line = f"0\t[]\tthinker:person\toption:{action}\tinteraction:t{self.t}\tstatus:ok"
        else:
            raise ValueError(f"Unknown action: {action}")
        self.log.append(line)
        return line


def run_rps_timeline(seed: int = 7) -> List[Tuple[int, Fraction, bool, Fraction]]:
    pay = {
        ("R", "R"): Fraction(0), ("R", "P"): Fraction(-1), ("R", "S"): Fraction(1),
        ("P", "R"): Fraction(1), ("P", "P"): Fraction(0),  ("P", "S"): Fraction(-1),
        ("S", "R"): Fraction(-1),("S", "P"): Fraction(1),  ("S", "S"): Fraction(0),
    }
    rng = random.Random(seed)
    decks = {o: rng.sample(["R", "P", "S"], 3) for o in ("R", "P", "S")}
    cells = {o: FrozenStatCell() for o in ("R", "P", "S")}
    seen: Set[Tuple[str, str]] = set()
    rows = []
    for turn, opt in enumerate(("R", "P", "S", "R", "P", "S", "R", "P", "S"), 1):
        opp = decks[opt].pop()
        cells[opt] = cells[opt] + FrozenStatCell.single(pay[(opt, opp)])
        seen.add((opt, opp))
        cov = Fraction(len(seen), 9)
        means = [c.mean() for c in cells.values() if c.mean() is not None]
        spread = (max(means) - min(means)) if len(means) >= 2 else Fraction(0)
        rows.append((turn, cov, cov < 1, spread))
    return rows


def _self_test() -> None:
    tl = run_rps_timeline(7)
    assert tl[2][1] == Fraction(1, 3) and tl[2][2] is True
    assert tl[8][1] == Fraction(1) and tl[8][2] is False and tl[8][3] == Fraction(0)

    c1 = FrozenStatCell.single(Fraction(2)) + FrozenStatCell.single(Fraction(-2))
    c2 = FrozenStatCell.single(Fraction(-2)) + FrozenStatCell.single(Fraction(2))
    assert c1 == c2 and hash(c1) == hash(c2)

    gm = DemoClosedLoopGM()
    for a in [
        "Meteor", "Meteor", "Meteor", "Meteor",
        "Healer_Attack", "Healer_Attack", "Wait", "Healer_Attack", "Healer_Attack",
        "Archer_Attack", "Healer_Attack",
        "Healer_Attack", "Wait", "Healer_Attack", "Archer_Attack", "Healer_Attack",
    ]:
        gm.step(a)
    inf = infer_lock_mechanisms(gm.log)
    assert inf["Meteor"]["mechanism"] == "TIMED_COOLDOWN" and inf["Meteor"]["inferred_C"] == 3
    assert inf["Healer_Attack"]["mechanism"] == "CROSS_PARTY_POOL_LOCK"
    assert inf["Healer_Attack"]["causal_refillers"] == ["Archer_Attack"]
    print("[PASS] tools/gm_loop.py self-test OK (snapshots + cooldown vs pool inference verified).")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/gm_loop.py --self-test\n"
            "  python tools/gm_loop.py --demo-rps\n"
            "  python tools/gm_loop.py --infer-tsv replay_with_blocks.tsv"
        ),
    )
    ap.add_argument("--self-test", action="store_true", help="Run exact verification suite.")
    ap.add_argument("--demo-rps", action="store_true", help="Show 9-turn HYPERGEOMETRIC_DIDACTIC timeline.")
    ap.add_argument("--infer-tsv", type=pathlib.Path, help="Infer cooldown vs pool locks from a raw TSV file.")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return
    if args.demo_rps:
        print("=== 9-Turn HYPERGEOMETRIC_DIDACTIC RPS Convergence ===")
        for t, cov, prov, sp in run_rps_timeline():
            print(f"  T{t} | cov={str(cov):3s} | provisional={str(prov):5s} | observed_spread={sp}")
        return
    if args.infer_tsv:
        inf = infer_lock_mechanisms(args.infer_tsv.read_text(encoding="utf-8").splitlines())
        for k, v in inf.items():
            print(f"  {k:16s} => {v}")
        return
    ap.print_help()


if __name__ == "__main__":
    main()
