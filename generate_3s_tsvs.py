"""Generate exact-integer TSVs for Tier J 3S Discrete 2A and 2B into ./tsv/."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SMASH = ("Warhammer", "Iron Mace", "Heavy Club")
SLICE = ("Longsword", "Katana", "Battle Axe", "Scimitar")
SPIKE = ("Trident", "Rapier", "Lance", "Shortsword", "Dagger")

M12 = (
    (0, -3, -2, 5),
    (-1, 0, 4, -3),
    (1, 3, -2, -2),
)
M23 = (
    (-2, 2, -2, -3, 5),
    (-1, 1, -2, 4, -2),
    (1, -1, 3, 0, -3),
    (2, -2, 1, -1, 0),
)
M31 = (
    (-3, -2, 5),
    (-1, 4, -3),
    (4, -2, -2),
    (-3, 1, 2),
    (3, -1, -2),
)


def build_2a() -> str:
    lines = [
        "' tier: J_3S_Discrete2A",
        "' module: tier_j_3s_discrete_2a",
        "' description: Discrete 3S (3x4x5 asymmetric weapon classes) — decoupled positive inflows, 47 interactions",
        "' participants: Smash, Slice, Spike",
        "' num_interactions: 47",
        "'consequence\tmod\t\"interaction\"\t\"thinker\"\t\"faction\"\t\"pool\"\t\"option\"\t\"vs\"\t\"party\"",
    ]
    inter_id = 0
    pairs = (
        ("Smash_vs_Slice", "Smash", SMASH, "Slice", SLICE, M12),
        ("Slice_vs_Spike", "Slice", SLICE, "Spike", SPIKE, M23),
        ("Spike_vs_Smash", "Spike", SPIKE, "Smash", SMASH, M31),
    )
    for party_name, c1, w1s, c2, w2s, mat in pairs:
        for i, w1 in enumerate(w1s):
            for j, w2 in enumerate(w2s):
                inter_id += 1
                val = mat[i][j]
                g1 = val if val > 0 else 0
                g2 = -val if val < 0 else 0
                lines.append(
                    f'{g1}\t\t"interaction":"{inter_id}"\t"thinker":"{c1}"\t"faction":"{c1}"\t"pool":"HP"\t"option":"{w1}"\t"vs":"{w2}"\t"party":"{party_name}"'
                )
                lines.append(
                    f'{g2}\t\t"interaction":"{inter_id}"\t"thinker":"{c2}"\t"faction":"{c2}"\t"pool":"HP"\t"option":"{w2}"\t"vs":"{w1}"\t"party":"{party_name}"'
                )
    return "\n".join(lines) + "\n"


def build_2b() -> str:
    lines = [
        "' tier: J_3S_Cycle2B",
        "' module: tier_j_3s_cycle_2b",
        "' description: 3S Across Time (60s batch cycle, +5/+3/+4 shifts, lcm(12,20,15)=60) — pure non-negative directed transfers",
        "' participants: Smash, Slice, Spike",
        "' cadence: Smash-Slice=5s(12x+5=60), Slice-Spike=3s(20x+3=60), Spike-Smash=4s(15x+4=60)",
        "' num_interactions: 47",
        "'consequence\tmod\t\"interaction\"\t\"thinker\"\t\"faction\"\t\"defender\"\t\"pool\"\t\"option\"\t\"vs\"\t\"cadence_s\"",
    ]
    inter_id = 0
    shifted = (
        ("Smash", SMASH, "Slice", SLICE, M12, 5, "poise_tolerance", 5),
        ("Slice", SLICE, "Spike", SPIKE, M23, 3, "torso_tolerance", 3),
        ("Spike", SPIKE, "Smash", SMASH, M31, 4, "joint_tolerance", 4),
    )
    for c1, w1s, c2, w2s, mat, shift, target_pool, cadence_s in shifted:
        for i, w1 in enumerate(w1s):
            for j, w2 in enumerate(w2s):
                inter_id += 1
                pressure = mat[i][j] + shift
                assert pressure >= 0
                lines.append(
                    f'{pressure}\t\t"interaction":"{inter_id}"\t"thinker":"{c1}"\t"faction":"{c1}"\t"defender":"{c2}"\t"pool":"{target_pool}"\t"option":"{w1}"\t"vs":"{w2}"\t"cadence_s":"{cadence_s}"'
                )
    return "\n".join(lines) + "\n"


def main() -> None:
    tsv_dir = Path("tsv")
    tsv_dir.mkdir(exist_ok=True)
    p2a = tsv_dir / "J_3S_Discrete2A.tsv"
    p2b = tsv_dir / "J_3S_Cycle2B.tsv"
    p2a.write_text(build_2a(), encoding="utf-8")
    p2b.write_text(build_2b(), encoding="utf-8")
    print(f"Wrote {p2a} ({p2a.stat().st_size} bytes) and {p2b} ({p2b.stat().st_size} bytes).\n")

    # Audit both new files directly with audit_tsv_suite
    from audit_tsv_suite import audit_file
    from monoid_v14 import MonoidEngine, COLLAPSE_SUM, all_equal

    audit_file(p2a)
    print()
    audit_file(p2b)

    # Extra 60s batch SUM verification on 2B (where 12:20:15 cadence equalizes SUM=60, not per-clash mean!)
    eng2b = MonoidEngine.from_tsv(p2b.read_text(encoding="utf-8"))
    th_sums = eng2b.measure(1, axes=["thinker"], collapse=COLLAPSE_SUM)
    pool_sums = eng2b.measure(1, axes=["pool"], collapse=COLLAPSE_SUM)
    print(f"\n  2B 60s Batch SUM Check -> thinkers={th_sums} (equal={all_equal(th_sums.values())})")
    print(f"                         -> pools={pool_sums} (equal={all_equal(pool_sums.values())})")


if __name__ == "__main__":
    main()