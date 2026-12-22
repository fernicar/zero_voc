# SPARRING_DIFF.md — Dual-Model Diff Log (Piccolo <-> Goku)

Tracks exact divergences between the Human/Tacit model ("Piccolo") and the
Formal Algebraic/CS model ("Goku"). Load alongside `SPEC_v14.md` so new
sessions inherit all verified guardrails immediately.

| # | Direction | Topic | Divergence / Catch | Locked-In v14 Upgrade |
|---|---|---|---|---|
| 1 | **Piccolo -> Goku** | Continuous Nash existence | Piccolo challenged applying Nash (1950) to infinite sliders `[0,1]^3`. | Use direct deviation proof or Glicksberg (1952) for compact continuous games. |
| 2 | **Piccolo -> Goku** | `N_ThreeParties` `5/4` vs `2` pool flux | v12/v13 `pool_flow_graph()` mixed thinkers and diluted incompatible units (`HP + stamina + boss_HP`). | Thinker-isolated branch Petri-net incidence (`audit_v14.analyze_branch_pool_petri_net` -> exact `4, 4, 4`). Floyd iff `max out-degree <= 1`, else DFS. |
| 3 | **Piccolo -> Goku** | `I_DemonCrusade` hidden cycles | Raw `leaf > 0` got fooled by per-cell offsets (`+4 vs +7`, `-1 vs -4`). | Interaction-aligned net-difference dominance (`outcome_A - outcome_B > 0`) in `audit_v14.interaction_aligned_dominance()`. |
| 4 | **Piccolo -> Goku** | Lazy uncollapsed stream (`sum` vs `mean`) | Stream holds uncollapsed empirical measure; `sum` is just the first collapse evaluator. | Pluggable `collapse=` functionals on `ConsequenceStream.measure(dim, collapse=...)`; supports ragged list lengths (`3, 2, N`). |
| 5 | **Goku -> Piccolo** | Float-free 3-slider 120-deg kernel | RGB/trig (`atan2/sin/cos/sqrt`) violated exact Z/Q. | 3-line pure-integer polynomial `P = C*(2*M^2 - D)/(3*M^4)` in `kernels_v14.IntegerSlider3DKernel`. |
| 6 | **Goku -> Piccolo** | Zero-caveat Haar vs. Mean-only + 3-Cosets | First-moment parity leaks `55.6%-61.1%` to DP under `0-HP` knockouts. | `ORBIT_INVARIANT` vs `MEAN_EQUALIZING_ONLY` + `Z3CubedHaarKernel` (Q-rank 26, DP=0.5) + 3-coset hidden-cycle partition. |
| 7 | **Goku -> Piccolo** | Label-invariant algebraic X-ray | Visual "diagonals" and row order are obfuscation artifacts. | Orthogonal `Sigma/Delta` split + pure-Fraction `exact_rank`, `sign_topology`, `row_multisets`, and `exact_gram_charpoly` in `audit_v14.dissect_bimatrix()`. |
| 8 | **Goku -> Piccolo** | Streaming `measure(dim)` & `O(unique)` RAM | Raw `stringstream` leaf lists grow `O(T)` and depend on TSV column order. | Order-independent `frozenset` keys, event-ID stripping, associative exact-rational `StatCell` monoids, cardinality `auto_axes()`. |
| 9 | **Piccolo -> Goku** | Node-scoped provisionality & nested roots | Local `ORBIT_INVARIANT` is not closed under parent-wrapping (Outside Option & Variance Downgrade). | Node-scoped defeasible certificates (`provisional=True`) + `audit_v14.audit_supergame()`. |
| 10 | **Piccolo -> Goku** | Randomizer contracts & parallel channels | Identical TSVs can come from shuffle-bags, seeded PRNGs, or CSPRNGs; one `d6` can run independent `d2 x d3` channels. | Explicit `randomizer_contract` on every certificate + exact-rational `audit_v14.audit_channel_independence()`. |
| 11 | **Piccolo -> Goku** | Do not inject unmodeled outer rules into a local TSV audit | Goku invented external `Race-to-10` / `0-HP` rules not present in `J_BeastSwarmA.tsv` and reported DP exploits as if the TSV itself failed. | Strictly separate **local TSV truth** (evaluated ONLY under the TSV's own declared rules) from **wrapper-sensitivity warnings**. |
| 12 | **Piccolo -> Goku** | Extirpate non-commutative / non-associative subtraction (`A - B`) from core | Goku's `dissect_bimatrix` relied on `Delta = A - B`, locking auditing to `N = 2` and fracturing self-similarity across `N` options, parties, factions, seats, pools, and nested mechanics. | Replaced core with subtraction-free **Commutative Monoid `(M, +, 0)` + `all_equal` + order `>`** (`monoid_v14.py`). Scales identically to any `N >= 1`; `A - B` matrix tools remain strictly optional add-ons. |
