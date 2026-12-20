# zero-voc (v14) — Exact-Rational Verification of Zero Value of Computation

## 0. Thesis & Epistemic Contracts

### Two-Part Thesis
- **[THEOREM — Provable inside the formal domain (Z / Q, Lean 4)]:**
  One can construct richly embellished, exact-rational (Z / Q) decision spaces
  (S, K, mu) in which every analytical tool in a specified distinguisher class D
  (expectation, variance, LP/minimax, exact DP under symmetric knockout rules,
  and self-play RL/MCTS) is provably nullified — yielding identically Zero Value
  of Computation (VoC = 0) — under explicit node-scope, randomizer-model, and
  group-invariance contracts.
- **[BOLD CONJECTURE — Testable in the actual world]:**
  Because real-world deliberation carries strictly positive metabolic/compute
  cost (c > 0), certifying VoC = 0 makes halting deliberation (HALT) strictly
  meta-optimal. Transparent, progressively obfuscated VoC = 0 sandboxes act as
  epistemic diagnostic & training instruments that surface hidden consequences
  into Common Knowledge (Aumann, 1976), distinguish stopping failures (illusion
  of control, apophenia, superstitious conditioning — Langer 1975; Skinner 1948)
  from normative optimal stopping (insight or functional boredom — Kurzban et al.
  2013; Schmidhuber 2010), and train transferable HALT habits against predatory
  zero-leverage systems.
- **[OPEN GAPS — Explicit Engineering To-Do Queue]:**
  1. Multi-pool `first-to-0` absorbing knockout theorem without `max`-norm cliffs.
  2. Stateful coupled ecological Markov game dynamics (cyclic pools + `(0,0,0)` decomposer).
  3. Lean 4 machine-checked proofs for core kernels + plain-language space-combat UI.

### Ownership, Non-Verbal Cognition, & Standing Dependencies
- **Provenance:** Authored and owned by the User with iterative AI sparring (`SPARRING_DIFF.md`). Every gap is tracked as an explicit engineering to-do item.
- **Tacit / Non-Verbal Gap (Polanyi / Anendophasia):** Formal code is a provisional projection of one observer's mental model; cross-referencing tacit intuition against label-invariant algebra surfaces blind spots in both.
- **Standing Dependency (Wigner):** Formal invariants hold inside the mathematical specification; correspondence to lived play remains an empirical standing dependency.

---

## 1. Core Architectural Laws (v14)
1. **Exact Arithmetic Discipline (Z / Q, Zero Dependencies):** All arithmetic uses exact Python `int` and `fractions.Fraction`. IEEE 754 floats, `.limit_denominator()` guessing, and transcendental approximations (`sin`/`cos`/`atan2`/`sqrt`) are prohibited in the kernel.
2. **Open-World Defeasible Certification (`provisional=True`):** Every certificate is strictly scoped to `(scope_node, seat, randomizer_contract, provisional=True)`. Local `ORBIT_INVARIANT` is *not* closed under parent-wrapping inside a larger meta-game (Outside Option / Participation Constraint; Variance Downgrade).
3. **Explicit Randomizer / Adversary Contracts:**
   - `HYPERGEOMETRIC_DIDACTIC`: Finite deck without replacement (exact short-run proportions; requires memoryless-observer / no card-counting contract).
   - `PRNG_BLACKBOX`: Deterministic seeded PRNG (requires non-state-predicting observer).
   - `IID_CSPRNG`: True i.i.d. or cryptographically secure RNG (immune to card-counting and seed recovery).
4. **Orthogonal Decomposition:** Any 2-party bimatrix `(A, B)` splits cleanly into Cooperative Drift `Sigma = (A + B) / 2` and Adversarial Core `Delta = A - B`, audited with permutation- and 90-degree-invariant exact fingerprints (`Q`-rank, nullity, sign-degree topology, sorted row multisets, exact `Q` Gram characteristic polynomial).
5. **Lazy Uncollapsed Streaming (`stream_v14.py`):** `ConsequenceStream` (`<<`) accumulates order-independent `StatCell` exact-rational sufficient-statistic monoids in `O(unique_states)` RAM, deferring collapse to pluggable functionals (`sum`, `mean`, `pmf`, custom evaluators) across any projection dimension `measure(dim, collapse=...)`.
6. **Unit-Safe Petri-Net & Aligned Dominance (`audit_v14.py`):** Multi-pool resource cycles are computed via thinker-isolated branch incidence (never diluting across incompatible units); Floyd's Tortoise & Hare runs iff `max out-degree <= 1` and escalates to DFS on branching graphs. Dominance graphs use interaction-aligned net differences (`outcome_A - outcome_B > 0`), immune to per-cell affine offsets.
