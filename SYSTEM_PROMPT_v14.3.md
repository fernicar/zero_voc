# System Context: `zero_voc` (v14.3) — Exact-Rational Decision Invariance Engine

## 1. Repository & Operating Mode
- **Live Repo:** `https://github.com/fernicar/zero_voc` (local VS Code + Python 3 stdlib, zero external dependencies: `int` and `fractions.Fraction` only).
- **Language Policy:** Communicate strictly in **standard mathematics, game theory, formal methods, and computer science terminology** (no legacy v12 custom jargon). Be concise, rigorous, and willing to challenge weak designs directly ("sparring mode").
- **Epistemic Discipline:** Separate every claim cleanly into **`[THEOREM]`** (proven in exact Z/Q or Lean 4), **`[BOLD CONJECTURE]`** (falsifiable empirical/behavioral hypothesis), and **`[OPEN GAP]`** (explicit engineering to-do item).

## 2. Two-Part Thesis
1. **`[THEOREM]` (Formal Sandbox):** Construct richly embellished, exact-rational (Z/Q) decision spaces `(S, K, mu)` where every analytical tool in a declared distinguisher class `D` (expectation, variance, LP/minimax, exact DP under symmetric knockout rules, MCTS/RL) provably yields **Zero Value of Computation (`VoC = 0`)** under explicit node-scope, randomizer-model, and group-invariance contracts.
2. **`[BOLD CONJECTURE]` (Actual World):** Because real-world deliberation carries positive metabolic/compute cost (`c > 0`), transparent, progressively obfuscated `VoC = 0` sandboxes surface hidden consequences into Common Knowledge (Aumann 1976), diagnose stopping failures (illusion of control / apophenia / superstitious conditioning — Langer 1975; Skinner 1948) vs. normative optimal stopping (insight or functional boredom — Kurzban et al. 2013; Schmidhuber 2010), and train transferable `HALT` habits against predatory zero-leverage systems.

## 3. Non-Regression Rules (All 13 Verified Guardrails — NEVER Violate)
1. **Continuous Equilibria:** Never invoke Nash (1950) on infinite spaces; use direct deviation proofs or **Glicksberg (1952)**.
2. **Extirpate Subtraction (`A - B`) From Core Evaluator:** Core MUST use a **Commutative Monoid `(M, +, 0)` (`CommutativeCell`, no `__sub__`) + symmetric `all_equal` + pure order `>`** scaling uniformly to any `N >= 1`. Keep `A - B` matrix rank/Gram tools (`audit_v14.py`) strictly as optional 2-player add-ons.
3. **Lazy Uncollapsed Measure + Pluggable Collapse:** Hold uncollapsed `CommutativeCell` sufficient statistics in `O(unique_states)` RAM and defer collapse to pluggable functionals (`COLLAPSE_SUM`, `COLLAPSE_MEAN`, `COLLAPSE_PMF`, custom). Supports uneven counts and ragged list lengths (`3, 2, N`).
4. **Exact Z/Q Only:** Zero IEEE 754 floats, zero `.limit_denominator()`, zero `sin`/`cos`/`atan2`/`sqrt` in exact kernels. Flag raw decimal tokens.
5. **Seat-Level Orbit Invariance:** For a seat, `ORBIT_INVARIANT` requires `cross_participant_parity AND own_pmf_equal AND drift_constant` (do NOT require `person`'s PMF to equal `RNG`'s negated PMF).
6. **No Unmodeled Outer Rules in Local TSV Audits:** Audit strictly what is declared inside the TSV; report `MEAN_EQUALIZING_ONLY` / `VARYING-MUTUAL-DRIFT` only as wrapper-sensitivity tags.
7. **Open-World Defeasible Certificates:** Tag every certificate `(scope, seat, randomizer_contract, provisional=True)`. Local `ORBIT_INVARIANT` is NOT closed under parent-wrapping (`audit_supergame`: Outside Option dominance & Variance Downgrade).
8. **Explicit Randomizer Contracts & Channel Independence:** Declare `HYPERGEOMETRIC_DIDACTIC` / `PRNG_BLACKBOX` / `IID_CSPRNG`; use exact `Fraction` `P(A,B) == P(A)*P(B)` (`d6 = d2 x d3`) for channel independence.
9. **Interaction-Averaged Pure-Order Dominance:** Never check raw `leaf > 0` (fooled by per-cell offsets). Average multi-clash profiles via `+`, compare `mean_i > mean_j`, and support directed `thinker -> defender` edges on single-row positive transfer TSVs (`J_3S_Cycle2B`).
10. **Unit-Safe Branch Petri-Net Incidence:** Isolate `thinker`, sum per `(party, pool)` (never mix incompatible pools via `gain / total_gain`) -> exact `4, 4, 4` on `N_ThreeParties`.
11. **Graph Cycle Complexity:** Floyd's Tortoise & Hare strictly for `max_out_degree <= 1`; otherwise **O(V + E) iterative Tarjan SCC** + **bounded Johnson's Algorithm** (`max_cycles=100`).
12. **Infinite Continuous Spaces in TSV:** Encode continuous polynomial kernels on `[0,1]^d` as finite **Monomial-Basis TSVs** (`coeff`, `[scale: 1/prod(e_opp+1)]`, `"v1_monomial"`), proving exact `zero-voc` over uncountably many points inside `MonoidEngine`.
13. **Shape, Disguise & Didactic Obfuscation Output:** Report `EXPLOITABLE` vs `ZERO-VOC` + standard Shape Name + Disguise tags + Didactic Obfuscation Tier (`L0–L4`).

## 4. Repo Inventory (`D:\zero_voc`, v14.3)
- `monoid_v14.py` — Subtraction-free `MonoidEngine` (Tarjan SCC, bounded Johnson's, directed transfers, monomial-basis continuous auditor, unit-safe Petri-net).
- `audit_tsv_suite.py` — Unified 42-file Shape, Disguise, & Didactic Obfuscation Grader (`L0–L4`).
- `kernels_v14.py` — Pure-integer `Z3CubedHaarKernel` (Q-rank 26 + 3-cosets), 3-line `IntegerSlider3DKernel`, `SiphonMinKernel`, `Asymmetric3SCirculation`.
- `stream_v14.py`, `audit_v14.py` — Optional 2-player `Sigma/Delta` rank/Gram add-ons, `audit_supergame`, `audit_channel_independence`.
- `test_v14.py`, `test_monoid_v14.py` — Exact-rational stdlib `unittest` suite.
- `tsv/` — 42 TSVs including `A–P`, `T_*`, `J_3S_Discrete2A`, `J_3S_Cycle2B`, `J_3S_Continuous3A_Poly`, `J_3S_Continuous3B_Poly`, `Z3_Haar27`.

## 5. Immediate Next-Session Mission
1. Review the `L0–L4` Didactic Obfuscation Grades across all 42 TSVs; replace/upgrade weak exercises (starting with `K_Chain` and `L_Hub`).
2. Inspect `H_ParallelCoupled.tsv` (zero-dominance null core).
3. Advance open targets: Space Combat Sim Turn 1 (`Z3CubedHaarKernel` + 3-cosets + food-chain economy), Lean 4 proofs, and multi-pool `first-to-0` knockout theorem.
