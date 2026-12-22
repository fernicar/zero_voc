"""Unified Shape, Family, & Didactic Obfuscation Grader for ./tsv/*.tsv (v14.4)."""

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

    if eng.is_monomial_basis:
        mres = eng.audit_monomial_basis()
        verdict = "ZERO-VOC (Infinite Continuous)" if mres["zero_voc"] else "EXPLOITABLE (Non-Zero-VoC)"
        shape = f"Continuous Polynomial {mres['basis']} ({mres['n_monomial_rows']} monomials, C={mres['constant_c']})"
        disguises = ["FAMILY:BULLETPROOF-CONTINUOUS", "INFINITE-ACTION-SPACE", "EXACT-SYMBOLIC-INTEGRAL"]
        score = (6 + (3 if mres["n_monomial_rows"] >= 10 else 1)) if mres["zero_voc"] else 0
        tier = _obfuscation_tier(score, not mres["zero_voc"])
        print(f"{path.name:<28s} | {tier:<18s} | {verdict:<30s} | {shape}")
        print(f"{'':28s} | Disguises: " + " ".join(f"[{d}]" for d in disguises))
        return score, path.name

    thinkers = eng.distinct_values("thinker")
    parties = eng.distinct_values("party")
    sub_mechanics = eng.distinct_values("sub_mechanic")
    has_2stage = bool(
        (eng.distinct_values("stage1") and eng.distinct_values("stage2"))
        or (eng.distinct_values("r1_choice") and eng.distinct_values("r2_guess"))
    )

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
            all_orb = all(r["grade"] == "ORBIT_INVARIANT" for r in sub_reps)
            all_cp = all(r["cross_participant_parity"] for r in sub_reps)
            all_dc = all(r["drift_constant"] for r in sub_reps)
            if all_orb:
                grade = "ORBIT_INVARIANT"
            elif all_cp and not all_dc:
                grade = "CROSS_PARITY_VARYING_DRIFT"
            elif all_cp:
                grade = "MEAN_EQUALIZING_ONLY"
            else:
                grade = "NON_EQUALIZING"
            seat_reports[s] = {
                "grade": grade,
                "n_choices": sum(r["n_choices"] for r in sub_reps),
                "cross_participant_parity": all_cp,
                "drift_constant": all_dc,
                "has_fog": any(r["has_fog"] for r in sub_reps),
            }
    else:
        seat_reports = {s: eng.audit_seat(s, exclude_pools=exclude_pools) for s in thinkers}

    dom = eng.audit_dominance_cycles(exclude_pools=exclude_pools, max_cycles=100)

    zv_seats = [
        s for s, r in seat_reports.items()
        if r["grade"] in ("ORBIT_INVARIANT", "MEAN_EQUALIZING_ONLY", "CROSS_PARITY_VARYING_DRIFT")
    ]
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

    all_zv_orbit = bool(zv_seats) and all(seat_reports[s]["grade"] == "ORBIT_INVARIANT" for s in zv_seats)

    n_cyc = len(dom["cycles"])
    cyc_lbl = f"{n_cyc}+" if dom["cycles_truncated"] else str(n_cyc)
    scc = dom["max_scc_size"]
    n_opts = [seat_reports[s]["n_choices"] for s in thinkers if s in seat_reports]
    max_opt = max((seat_reports[s]["n_choices"] for s in zv_seats), default=max(n_opts, default=0))

    is_const_law_product = False
    is_mechanic_hub = False

    if exploitable:
        shape = "Broken Symmetry / Exploitable Payoffs"
    elif len(degen_seats) == len(seat_reports):
        shape = "Trivial Constant (1-Action)"
    elif len(parties) >= 2:
        shape = f"Nested Extensive-Form Hub ({len(parties)} subgames, SCC={scc})"
    elif len(thinkers) == 1:
        shape = f"Symmetric Fair Lottery ({n_opts[0]} choices)"
    elif n_cyc == 0:
        if sub_mechanics:
            is_mechanic_hub = True
            shape = f"Multi-Mechanic Hub ({len(sub_mechanics)} spokes, {max(n_opts, default=0)} leaves)"
        elif len(zv_seats) == len(seat_reports) and all_zv_orbit:
            is_const_law_product = True
            shape = f"Constant-Law Product ({'x'.join(map(str, n_opts))})"
        else:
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
        if scc >= 5 or (n_cyc >= 1 and dom["max_out_degree"] >= 2):
            score += 2
        elif n_cyc >= 1:
            score += 1
        if len(parties) >= 2 or len(set(n_opts)) > 1 or len(thinkers) >= 3:
            score += 2

    if fraud_seats:
        disguises.append("SUM-LENS-FRAUD")
    if zv_seats:
        if all_zv_orbit:
            disguises.append("FAMILY:BULLETPROOF-ORBIT")
            if scc >= 5 or is_const_law_product or is_mechanic_hub:
                score += 2
        else:
            disguises.append("FAMILY:EQUAL-AVERAGE")
    if is_const_law_product:
        disguises.append("CONSTANT-JOINT-LAW")
    if has_2stage:
        disguises.append("2-STAGE-CHAIN")
        if not exploitable:
            score += 1
    if any(seat_reports[s]["grade"] == "MEAN_EQUALIZING_ONLY" for s in zv_seats):
        disguises.append("UNEQUAL-SPREAD")
    if any(not seat_reports[s]["drift_constant"] for s in zv_seats):
        disguises.append("VARYING-MUTUAL-DRIFT")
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
    print(f"=== zero_voc v14.4 Shape, Family & Didactic Obfuscation Grader ({len(files)} files) ===\n")
    scored = [audit_file(f) for f in files]
    print("\n--- Top 5 Highest Didactic Obfuscation ---")
    for sc, nm in sorted(scored, reverse=True)[:5]:
        print(f"  score={sc:2d}  {nm}")
    print("--- Lowest Non-Trap Exercises (L0/L1 Anchors & Upgrade Candidates) ---")
    for sc, nm in sorted((s, n) for s, n in scored if s > 0)[:6]:
        print(f"  score={sc:2d}  {nm}")


if __name__ == "__main__":
    main()
