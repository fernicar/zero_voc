"""Unified Shape, Family, Structural Depth, & Elegance Grader for ./tsv/*.tsv (v14.4)."""

from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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


def _elegance_tier(elegance: Fraction, exploitable: bool) -> str:
    if exploitable:
        return "TRAP"
    if elegance == 0:
        return "0-Trivial(0)"
    if elegance >= 3:
        return f"S-Gem({elegance})"
    if elegance >= 2:
        return f"A-Elegant({elegance})"
    if elegance >= 1:
        return f"B-Clean({elegance})"
    return f"C-Packed({elegance})"


def _parse_exact_fraction(tok: str) -> Optional[Fraction]:
    s = tok.strip()
    if not s:
        return None
    try:
        return Fraction(s)
    except ValueError:
        return None


def _extract_tags(cols: List[str]) -> Dict[str, str]:
    tags: Dict[str, str] = {}
    for cell in cols[2:]:
        c = cell.strip()
        if ":" not in c:
            continue
        k, v = c.split(":", 1)
        tags[k.strip().strip('"')] = v.strip().strip('"')
    return tags


def _detect_ledger_redundancy(
    rows_by_iid: Dict[str, Dict[str, Fraction]],
    thinkers: List[str],
    n_pools: int,
    unknown_mod: bool,
) -> Tuple[Optional[str], int]:
    """Detect exact affine / constant-sum functional dependency across participant ledgers."""
    if unknown_mod or len(thinkers) < 2 or n_pools != 1 or not rows_by_iid:
        return None, 0
    complete = [d for d in rows_by_iid.values() if len(d) == len(thinkers)]
    if len(complete) < 2:
        return None, 0

    sums = {sum(d.values(), Fraction(0, 1)) for d in complete}
    if len(sums) == 1:
        c = next(iter(sums))
        tag = "ZERO-SUM-DUAL" if c == 0 else f"CONSTANT-SUM-DUAL({c})"
        return tag, 1

    if len(thinkers) == 2:
        t0, t1 = thinkers[0], thinkers[1]
        pairs = [(d[t0], d[t1]) for d in complete]
        x0, y0 = pairs[0]
        diff_pt = next(((x, y) for x, y in pairs[1:] if x != x0), None)
        if diff_pt is None:
            if len({y for _, y in pairs}) == 1:
                return "AFFINE-LEDGER-DUAL", 1
        else:
            x1, y1 = diff_pt
            alpha = (y1 - y0) / (x1 - x0)
            beta = y0 - alpha * x0
            if all(y == alpha * x + beta for x, y in pairs):
                return f"AFFINE-LEDGER-DUAL({alpha}x+{beta})", 1

    return None, 0


def _syntactic_profile(text: str, is_monomial_basis: bool, has_decimal_tokens: bool) -> dict:
    """Measure exact rational Coefficient Height, Syntactic Packing, and Affine Ledger Redundancy."""
    max_height = 1
    max_mod_depth = 0
    distinct_mods = set()
    has_decimal_mod = False
    unknown_mod = False

    rows_by_iid: Dict[str, Dict[str, Fraction]] = {}
    thinkers_seen = set()
    pools_seen = set()

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("'"):
            continue
        cols = raw_line.split("\t")
        if not cols:
            continue
        val = _parse_exact_fraction(cols[0])
        eff_val = val
        if val is not None:
            max_height = max(max_height, abs(val.numerator), val.denominator)
        if len(cols) >= 2 and cols[1].strip():
            mod_str = cols[1].strip()
            if not is_monomial_basis:
                distinct_mods.add(mod_str)
                inner = mod_str[1:-1] if (mod_str.startswith("[") and mod_str.endswith("]")) else mod_str
                ops = [p.strip() for p in inner.split(",") if p.strip()]
                max_mod_depth = max(max_mod_depth, len(ops))
                for op in ops:
                    if ":" in op:
                        op_name, arg = op.split(":", 1)
                        op_name = op_name.strip().lower()
                        arg = arg.strip()
                        if "." in arg:
                            has_decimal_mod = True
                        for sub in arg.replace("..", " ").split():
                            f = _parse_exact_fraction(sub)
                            if f is not None:
                                max_height = max(max_height, abs(f.numerator), f.denominator)
                        arg_f = _parse_exact_fraction(arg)
                        if eff_val is not None and arg_f is not None and op_name == "offset":
                            eff_val = eff_val + arg_f
                        elif eff_val is not None and arg_f is not None and op_name == "scale":
                            eff_val = eff_val * arg_f
                        else:
                            unknown_mod = True
                    else:
                        unknown_mod = True

        if not is_monomial_basis and eff_val is not None:
            tags = _extract_tags(cols)
            iid = tags.get("interaction")
            th = tags.get("thinker")
            pl = tags.get("pool", "")
            if iid and th:
                thinkers_seen.add(th)
                pools_seen.add(pl)
                rows_by_iid.setdefault(iid, {})
                rows_by_iid[iid][th] = rows_by_iid[iid].get(th, Fraction(0, 1)) + eff_val

    bit_height = max(1, max_height.bit_length())
    packing_cost = 0
    if not is_monomial_basis:
        packing_cost += max_mod_depth
        if len(distinct_mods) >= 2:
            packing_cost += 1
    if has_decimal_tokens or has_decimal_mod:
        packing_cost += 1

    redundancy_tag: Optional[str] = None
    redundancy_cost = 0
    if not is_monomial_basis:
        redundancy_tag, redundancy_cost = _detect_ledger_redundancy(
            rows_by_iid, sorted(thinkers_seen), len(pools_seen), unknown_mod
        )
        packing_cost += redundancy_cost

    return {
        "max_height": max_height,
        "bit_height": bit_height,
        "max_mod_depth": max_mod_depth,
        "distinct_mods": len(distinct_mods),
        "packing_cost": packing_cost,
        "redundancy_tag": redundancy_tag,
        "redundancy_cost": redundancy_cost,
        "has_decimal_mod": has_decimal_mod,
        "syntactic_cost": bit_height + packing_cost,
    }


def _audit_file_detailed(path: Path, print_details: bool = True) -> dict:
    text = path.read_text(encoding="utf-8")
    eng = MonoidEngine.from_tsv(text, scope=path.stem)
    prof = _syntactic_profile(text, eng.is_monomial_basis, bool(eng.decimal_tokens))

    if eng.is_monomial_basis:
        mres = eng.audit_monomial_basis()
        exploitable = not mres["zero_voc"]
        verdict = "ZERO-VOC (Infinite Continuous)" if mres["zero_voc"] else "EXPLOITABLE (Non-Zero-VoC)"
        shape = f"Continuous Polynomial {mres['basis']} ({mres['n_monomial_rows']} monomials, C={mres['constant_c']})"
        disguises = ["FAMILY:BULLETPROOF-CONTINUOUS", "INFINITE-ACTION-SPACE", "EXACT-SYMBOLIC-INTEGRAL"]
        score = (6 + (3 if mres["n_monomial_rows"] >= 10 else 1)) if mres["zero_voc"] else 0
        elegance = Fraction(0, 1) if exploitable else Fraction(score, prof["syntactic_cost"])
        tier = _obfuscation_tier(score, exploitable)
        etier = _elegance_tier(elegance, exploitable)
        line1 = f"{path.name:<28s} | {tier:<18s} | {etier:<16s} | {verdict:<30s} | {shape}"
        line2 = (
            f"{'':28s} | Disguises: "
            + " ".join(f"[{d}]" for d in disguises)
            + f" | Height={prof['max_height']} ({prof['bit_height']}b), Pack={prof['packing_cost']}"
        )
        if print_details:
            print(line1)
            print(line2)
        return {
            "name": path.name,
            "score": score,
            "elegance": elegance,
            "exploitable": exploitable,
            "prof": prof,
            "lines": (line1, line2),
        }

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
    if prof["redundancy_tag"]:
        disguises.append(prof["redundancy_tag"])
    if prof["distinct_mods"] >= 2:
        disguises.append(f"MBA-PACKING({prof['distinct_mods']}x{prof['max_mod_depth']})")
    elif prof["max_mod_depth"] >= 1:
        disguises.append(f"AFFINE-MOD-WRAP(ops={prof['max_mod_depth']})")
    if prof["bit_height"] >= 5:
        disguises.append(f"HIGH-HEIGHT(H={prof['max_height']},{prof['bit_height']}b)")
    if eng.decimal_tokens or prof["has_decimal_mod"]:
        disguises.append("DECIMAL-PRECISION-RISK")

    elegance = Fraction(0, 1) if exploitable else Fraction(score, prof["syntactic_cost"])
    tier = _obfuscation_tier(score, exploitable)
    etier = _elegance_tier(elegance, exploitable)
    tag_str = " ".join(f"[{d}]" for d in disguises) if disguises else "[NONE]"
    line1 = f"{path.name:<28s} | {tier:<18s} | {etier:<16s} | {verdict:<30s} | {shape}"
    line2 = (
        f"{'':28s} | Disguises: {tag_str} | "
        f"Height={prof['max_height']} ({prof['bit_height']}b), Pack={prof['packing_cost']}"
    )
    if print_details:
        print(line1)
        print(line2)
    return {
        "name": path.name,
        "score": score,
        "elegance": elegance,
        "exploitable": exploitable,
        "prof": prof,
        "lines": (line1, line2),
    }


def audit_file(path: Path) -> Tuple[int, str]:
    res = _audit_file_detailed(path, print_details=True)
    return res["score"], res["name"]


def main() -> None:
    parser = argparse.ArgumentParser(description="zero_voc v14.4 Shape, Depth & Elegance Grader")
    parser.add_argument("--all", action="store_true", help="Print every file (verbose mode)")
    parser.add_argument("--only", type=str, default="", help="Comma-separated name substrings to print in detail")
    args = parser.parse_args()

    filters = [tok.strip().lower() for tok in args.only.split(",") if tok.strip()]
    tsv_dir = Path("tsv")
    files = sorted(tsv_dir.glob("*.tsv"))

    results = []
    errors = []
    for f in files:
        try:
            r = _audit_file_detailed(f, print_details=False)
            results.append(r)
        except Exception as exc:
            errors.append((f.name, exc))

    traps = [r for r in results if r["exploitable"]]
    non_traps = [r for r in results if not r["exploitable"]]

    print(
        f"=== zero_voc v14.4 Audit ({len(files)} files: "
        f"{len(non_traps)} ZERO-VOC, {len(traps)} TRAP, {len(errors)} ERROR) ==="
    )

    if errors:
        print("\n!!! PARSE / AUDIT ERRORS !!!")
        for nm, exc in errors:
            print(f"  ERROR {nm}: {exc}")

    if args.all:
        print()
        for r in results:
            print(r["lines"][0])
            print(r["lines"][1])
    elif filters:
        matched = [r for r in results if any(tok in r["name"].lower() for tok in filters)]
        print(f"\n--- Matching ({args.only}) [{len(matched)} files] ---")
        for r in matched:
            print(r["lines"][0])
            print(r["lines"][1])
        unexpected_traps = [r for r in traps if not r["name"].startswith("T_")]
        if unexpected_traps:
            print("\n!!! UNEXPECTED EXPLOITABLE FILES (Non-T_*) !!!")
            for r in unexpected_traps:
                print(r["lines"][0])
    else:
        unexpected_traps = [r for r in traps if not r["name"].startswith("T_")]
        if unexpected_traps:
            print("\n!!! UNEXPECTED EXPLOITABLE FILES (Non-T_*) !!!")
            for r in unexpected_traps:
                print(r["lines"][0])
                print(r["lines"][1])

    print("\n--- Top 5 Highest Structural Depth ---")
    for r in sorted(non_traps, key=lambda x: (x["score"], x["elegance"]), reverse=True)[:5]:
        print(f"  depth={r['score']:2d}  elegance={str(r['elegance']):>5s}  H={r['prof']['max_height']:<4d}  {r['name']}")

    print("--- Top 8 Highest Elegance (Essential Depth / [Bit-Height + Packing]) ---")
    for r in sorted(non_traps, key=lambda x: (x["elegance"], x["score"]), reverse=True)[:8]:
        print(
            f"  elegance={str(r['elegance']):>5s}  depth={r['score']:2d}  "
            f"bits={r['prof']['bit_height']}  pack={r['prof']['packing_cost']}  {r['name']}"
        )

    packed = [r for r in non_traps if r["score"] > 0 and r["elegance"] < 1]
    print("--- Syntactically Packed / High-Height Candidates (Elegance < 1, Non-Trap) ---")
    if packed:
        for r in sorted(packed, key=lambda x: (x["elegance"], -x["score"])):
            print(
                f"  elegance={str(r['elegance']):>5s}  depth={r['score']:2d}  "
                f"H={r['prof']['max_height']:<4d} ({r['prof']['bit_height']}b)  pack={r['prof']['packing_cost']}  {r['name']}"
            )
    else:
        print("  (none)")


if __name__ == "__main__":
    main()
