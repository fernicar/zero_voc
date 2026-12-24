<!-- TARGET: pending_research/HANDOFF_02_BAIT_GENERATOR_AND_BRUSHES.md -->
# HANDOFF 02 — Cycle-Space Brushes, Cube-Flip Pullbacks & Minimal Zero-Sum Synthesis Manual

> **Companion to:** `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md`
> **Implemented CLI Tool:** `python tools/bait_lab.py --help` (`--audit-7x5`, `--audit-cubeflip`, `--emit-7x5`, `--emit-cubeflip`)

---

## 1. Complete Algebraic Basis of `VoC = 0` Table Disturbers ("Brushes")
Every integer perturbation $D$ preserving exact `VoC = 0` on all rows and columns belongs to the **Graph Cycle Space** (Brualdi & Ryser 1991; Hodge curl space):
* **Rectangular $m \times n$ ($K_{m,n}$, dimension $(m-1)(n-1)$):** Spanned entirely by **`2 × 2` Ryser switches** (`+1, -1 / -1, +1`, embedded Matching Pennies squares) via `tools/bait_lab.py:apply_ryser_brush`.
* **Skew-Symmetric $n \times n$ ($K_n$, dimension $\binom{n-1}{2}$):** Spanned entirely by **oriented `3`-cycles** (embedded RPS triangles) via `tools/bait_lab.py:apply_rps_brush`.

## 2. Measure-Preserving Pullback Factory & All-8 `ORBIT_INVARIANT` Cube Flip
For any measure-preserving bijection $T : S \to S$ and skew-symmetric `VoC = 0` kernel $K$, any rational linear combination $\sum_k \alpha_k K(T_k(v_1), T_k(v_2))$ preserves exact skew-symmetry, `VoC = 0`, and $O(N)$ monoid structure.
* **Verified Construction (`K + K_{T_b}` with $T_b(a,b,c)=(a,1-b,c)$):** Eliminates the dead zero rows on `None` `(0,0,0)` and `All-3` `(1,1,1)` of `{0,1}³`, yielding an **all-8 `ORBIT_INVARIANT`** `8 × 8` table (`Q-rank = 4`, identical sorted row multiset `[-3, -1, 0, 0, 0, 0, +1, +3]` on all 8 vertices; exportable via `python tools/bait_lab.py --emit-cubeflip`).
* **Continuous `[0,1]³` Collapse:** `P_sf + P_sf ∘ T_b` collapses the entire 1D dead diagonal $a=b=c$ down to one isolated center point `(1/2, 1/2, 1/2)`.
* **Two Guardrails:** Apply $T$ to **both** inputs to preserve skew-symmetry; never take equal `+1` sums of all 3 single-axis flips on `{0,1}³` because $K + K_{T_a} + K_{T_b} + K_{T_c} \equiv 0$ identically (48 cube pullbacks span a 3D subspace).

## 3. Minimal (Irreducible) Zero-Sum Partition Catalog (`[-5..5]`, No Zeros)
A **minimal zero-sum row** has sum `0`, zero `0`s, and **no non-empty proper subset summing to `0`** (eliminating `x + (-x)` mirror pairs and early sub-cancellations). With Gross Stake $S = \sum_{r_i>0} r_i$ and Latent Stake $\Delta_{\min} = \min(S - M^+, S + M^-)$:
* **Length `3` (6 partitions, all $\Delta_{\min}=0$ by Pigeonhole):** `[5,-4,-1]`, `[5,-3,-2]`, `[4,-3,-1]`, `[4,-2,-2]`, `[3,-2,-1]`, `[2,-1,-1]`.
* **Length `4` (11 total; 7 hidden-stake $\Delta_{\min} > 0$):** Peak hidden-stake `[5,3,-4,-4]` ($\Delta=3, S=8$), `[5,2,-4,-3]` ($\Delta=2, S=7$), `[4,2,-3,-3]` ($\Delta=2, S=6$).
* **Length `5` (13 total; 11 hidden-stake $\Delta_{\min} > 0$):** Peak hidden-stake `[5,5,-4,-4,-2]` & `[5,5,-4,-3,-3]` ($\Delta=5, S=10$), `[5,4,-3,-3,-3]` ($\Delta=4, S=9$), `[4,4,-3,-3,-2]` ($\Delta=4, S=8$).

## 4. Verified Zero-Mirror Doubly-Zero-Sum Seeds *(Part-2B `+5/+3/+4` Compatible)*
* **`3 × 4` (rank `2/2`, `min ≥ -5`):** `[[3,-2,-5,4], [-5,3,1,1], [2,-1,4,-5]]` (every column is minimal zero-sum).
* **`4 × 5` (rank `3/3`, `min ≥ -3`):** `[[4,-3,-3,-2,4], [-2,5,-2,1,-2], [-3,1,4,-3,1], [1,-3,1,4,-3]]`.
* **`5 × 3` (rank `2/2`, `min ≥ -4`):** `[[5,-2,-3], [-2,5,-3], [-2,-2,4], [3,-4,1], [-4,3,1]]`.
*(For fresh custom sizes beyond these seeds, use an optional external OR-Tools CP-SAT search imposing `sum_row == 0`, `sum_col == 0`, `M[i,j] != 0`, `x + y != 0` per row/col, distinct rows, and minimal `L1` spread; verify outputs via `tools/bait_lab.py`.)*
