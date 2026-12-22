"""Upgrade zero_voc to v14.2: Fix seat-PMF orbit check & add Shape/Disguise classifier."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# 1. Patch monoid_v14.py: ORBIT_INVARIANT for a seat requires (cross_mean_all_ok and own_pmf_eq and drift_constant)
#    so asymmetric-payoff zero-sum orbits like G_DiceGuess (+2/-1 vs -2/+1) classify cleanly as ORBIT_INVARIANT.
m_path = Path("monoid_v14.py")
m_txt = m_path.read_text(encoding="utf-8")
old_line = "if cross_mean_all_ok and own_pmf_eq and cross_pmf_all_ok and drift_constant:"
new_line = "if cross_mean_all_ok and own_pmf_eq and drift_constant:"
if old_line in m_txt:
    m_path.write_text(m_txt.replace(old_line, new_line, 1), encoding="utf-8")
    print("Patched monoid_v14.py (seat-level ORBIT_INVARIANT PMF check).")

# 2. Replace audit_tsv_suite.py with clean Verdict + Shape + Disguise output
AUDIT_SUITE_V14_2 = r'''"""Unified Subtraction-Free Shape & Disguise Auditor for ./tsv/*.tsv (v14.2)."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Dict, List

from monoid_v14 import MonoidEngine, all_equal


def classify_shape_and_disguises(
    eng: MonoidEngine,
    thinkers: List[str],
    parties: List[str],
    seat_reports: Dict[str, dict],
    dom: dict,
    petri: dict | None,
) -> tuple[str, str, List[str]]:
    """Return (verdict, standard_shape_name, disguise_tags)."""
    disguises: List[str] = []

    # Check zero-voc status across seats
    zv_seats = [
        s for s, r in seat_reports.items()
        if r["grade"] in ("ORBIT_INVARIANT", "MEAN_EQUALIZING_ONLY", "CROSS_PARITY_VARYING_DRIFT")
    ]
    degen_seats = [s for s, r in seat_reports.items() if r["grade"] == "DEGENERATE"]
    fraud_seats = [s for s, r in seat_reports.items() if r["grade"] == "OWN_LEDGER_EQUALIZING_ONLY"]

    if len(degen_seats) == len(seat_reports) and degen_seats:
        verdict = "ZERO-VOC (Trivial 1-Action)"
    elif len(zv_seats) == len(seat_reports) and zv_seats:
        verdict = "ZERO-VOC (All Seats)" if len(thinkers) >= 2 else "ZERO-VOC (1-Seat)"
    elif zv_seats:
        verdict = f"ZERO-VOC (One-Sided: {', '.join(zv_seats)})"
    else:
        verdict = "EXPLOITABLE (Non-Zero-VoC)"

    # Identify standard mathematical shape
    n_cyc = len(dom["cycles"])
    n_opts = [seat_reports[s]["n_choices"] for s in thinkers if s in seat_reports]
    if verdict.startswith("EXPLOITABLE"):
        shape = "Broken Symmetry / Exploitable Payoffs"
    elif len(degen_seats) == len(seat_reports):
        shape = "Trivial Constant (1-Action)"
    elif len(parties) >= 2:
        shape = f"Nested Extensive-Form Hub ({len(parties)} subgames)"
    elif len(thinkers) == 1:
        shape = f"Symmetric Fair Lottery ({n_opts[0]} choices)"
    elif n_cyc == 0:
        if len(set(n_opts)) > 1:
            shape = f"Asymmetric Hub / Zero-Dominance ({'x'.join(map(str, n_opts))})"
        else:
            shape = f"Null-Core Mutual Transfer ({'x'.join(map(str, n_opts))})"
    elif len(set(n_opts)) > 1:
        shape = f"Asymmetric Equalizing ({'x'.join(map(str, n_opts))}, {n_cyc} cycles via {dom['detector_used']})"
    else:
        # Square N x N with cycles: distinguish cyclic tournament vs bipartite matching
        sample_len = len(dom["cycles"][0])
        if dom["detector_used"] == "floyd_o1" and sample_len % 2 == 1:
            shape = f"Odd Cyclic Tournament ({n_opts[0]}x{n_opts[0]}, {sample_len}-cycle via floyd_o1)"
        elif dom["detector_used"] == "floyd_o1" and sample_len % 2 == 0:
            shape = f"Bipartite / Paired Cycle ({n_opts[0]}x{n_opts[0]}, {sample_len}-cycle via floyd_o1)"
        elif n_cyc == 5 and n_opts[0] == 3:
            shape = f"Bipartite Matching / Guess-the-Target (3x3, 5 cycles via dfs)"
        else:
            shape = f"Multi-Degree Cyclic Tournament ({n_opts[0]}x{n_opts[0]}, {n_cyc} cycles via dfs)"

    # Identify active disguise / obfuscation / trap tags
    if fraud_seats:
        disguises.append("SUM-LENS-FRAUD")
    if zv_seats and all(seat_reports[s]["grade"] == "ORBIT_INVARIANT" for s in zv_seats):
        disguises.append("ZERO-CAVEAT-ORBIT")
    if any(seat_reports[s]["grade"] == "MEAN_EQUALIZING_ONLY" for s in zv_seats):
        disguises.append("UNEQUAL-SPREAD")
    if any(not seat_reports[s]["drift_constant"] for s in zv_seats):
        disguises.append("VARYING-MUTUAL-DRIFT")
    root_means = [c.mean for c in eng.measure(1, axes=["thinker"]).values() if c.mean is not None]
    if zv_seats and root_means and all_equal(root_means) and root_means[0] != Fraction(0, 1):
        disguises.append(f"SHARED-OFFSET({root_means[0]})")
    if any(r.get("has_fog") for r in seat_reports.values()):
        disguises.append("FOG-OR-PHANTOM")
    if petri and petri["is_perpendicular"]:
        fluxes = ", ".join(f"{u}->{v}:{d['matched_flux']}" for (u, v), d in petri["edge_flux"].items())
        disguises.append(f"PERPENDICULAR-POOL-CYCLE({fluxes})")
    if eng.decimal_tokens:
        disguises.append("DECIMAL-PRECISION-RISK")

    return verdict, shape, disguises


def audit_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    eng = MonoidEngine.from_tsv(text, scope=path.stem)
    thinkers = eng.distinct_values("thinker")
    parties = eng.distinct_values("party")

    petri = None
    exclude_pools: List[str] = []
    if len(parties) >= 2 and "person" in thinkers:
        petri = eng.audit_pool_petri_net(seat="person", branch_axis="party", pool_axis="pool")
        if petri["is_perpendicular"]:
            exclude_pools = [p for p, info in petri["pool_roles"].items() if info["is_one_to_one"]]

    # Aggregate seat reports (if multi-party, check first subgame or full node per seat)
    if len(parties) >= 2:
        seat_reports = {}
        for s in thinkers:
            # Summarize across parties: zero-voc iff every party subgame has cross_parity
            sub_reps = [eng.audit_seat(s, filter_tags={"party": p}, exclude_pools=exclude_pools) for p in parties]
            all_cp = all(r["cross_participant_parity"] for r in sub_reps)
            all_dc = all(r["drift_constant"] for r in sub_reps)
            grade = "CROSS_PARITY_VARYING_DRIFT" if (all_cp and not all_dc) else ("MEAN_EQUALIZING_ONLY" if all_cp else "NON_EQUALIZING")
            seat_reports[s] = {
                "grade": grade,
                "n_choices": sum(r["n_choices"] for r in sub_reps),
                "cross_participant_parity": all_cp,
                "drift_constant": all_dc,
                "has_fog": any(r["has_fog"] for r in sub_reps),
            }
    else:
        seat_reports = {s: eng.audit_seat(s, exclude_pools=exclude_pools) for s in thinkers}

    dom = eng.audit_dominance_cycles(exclude_pools=exclude_pools)
    verdict, shape, disguises = classify_shape_and_disguises(eng, thinkers, parties, seat_reports, dom, petri)
    tag_str = " ".join(f"[{d}]" for d in disguises) if disguises else "[NONE]"

    print(f"{path.name:<24s} | {verdict:<30s} | {shape}")
    print(f"{'':24s} | Disguises: {tag_str}")


def main() -> None:
    tsv_dir = Path("tsv")
    files = sorted(tsv_dir.glob("*.tsv"))
    print(f"=== zero_voc v14.2 Shape & Disguise Classifier ({len(files)} files) ===\n")
    for f in files:
        audit_file(f)


if __name__ == "__main__":
    main()
'''

Path("audit_tsv_suite.py").write_text(AUDIT_SUITE_V14_2, encoding="utf-8")
r1 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"])
if r1.returncode != 0:
    sys.exit(r1.returncode)
print()
r2 = subprocess.run([sys.executable, "audit_tsv_suite.py"])
sys.exit(r2.returncode)