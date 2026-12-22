"""Unified Subtraction-Free Batch Auditor for ./tsv/*.tsv (v14.1).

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
