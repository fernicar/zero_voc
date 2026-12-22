# `zero_voc` Curated Golden Mechanic Gallery (`v14.4`)

> **Epistemic Boundary:** Numeric columns (`Depth`, `Elegance`, `Height`, `Pack`, `Family`) are deterministic exact-rational invariants verified by `audit_tsv_suite.py` (`monoid_v14.py`). Qualitative sections (**Inferred Protocol**, **Mnemonic Cohesion**, **Playability Medium**, **Pros / Cons**) are subjective AI design reviews kept out of the raw `.tsv` data files.

## Playability Medium Scale
- **Beans & Bottlecaps:** Playable face-to-face with hands, 1 die, or a small pile of tokens; zero mental arithmetic beyond counting `0–3`.
- **Card + Tokens:** Playable live with a small 1-page reference chart and counters (no calculator needed).
- **Calculator / Code:** Requires software, symbolic integration, or large-table lookup to resolve.

---

## Summary Leaderboard (Selected Golden Mechanics & Anchors)

| Mechanic | Family | Depth | Elegance | Height / Pack | Medium | Mnemonic Cohesion |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `I_CrownHierarchy.tsv` | `BULLETPROOF-ORBIT` | `L4-Boss(9)` | `S-Gem(9)` | `H=1 (1b), P=0` | Card + Tokens | **Medium** (1 Apex vs 3 Wardens vs 3 Raiders; Warden-vs-Raider edges need a small diagram) |
| `I_Attrition.tsv` / `I_AttritionBase.tsv` | `EQUAL-AVERAGE` | `L4-Boss(9)` | `S-Gem(3)` | `H=5..6 (3b), P=0` | Card + Tokens | **High** (Healer stalls, Shields cycle, DPS bleeds both sides) |
| `J_3S_CommonsTrap.tsv` | `EQUAL-AVERAGE` | `L3-Advanced(6)` | `S-Gem(3)` | `H=3 (2b), P=0` | **Beans & Bottlecaps** | **High** (Harvest enriches the commons, Scorch ruins it; pairwise RPS edge) |
| `H_ParallelCoupled.tsv` | `BULLETPROOF-ORBIT` | `L3-Advanced(6)` | `S-Gem(3)` | `H=3 (2b), P=0` | **Beans & Bottlecaps** | **High** (One fair `d6`: bet on parity vs. low/mid/high range) |
| `M_AlchemyQueue.tsv` | `BULLETPROOF-ORBIT` | `L3-Advanced(8)` | `S-Gem(8)` | `H=1 (1b), P=0` | **Beans & Bottlecaps** | **Medium** (Prime beats Invert on every reagent, but cross-element sweeps need learning) |
| `N_ThreeParties.tsv` | `EQUAL-AVERAGE` | `L3-Advanced(7)` | `A-Elegant(7/3)` | `H=4 (3b), P=0` | Card + Tokens | **High** (Archers/Healers/Lancers feed reload $\to$ faith $\to$ stamina $\to$ reload) |
| `L_HubBulletproof.tsv` | `BULLETPROOF-ORBIT` | `L3-Advanced(6)` | `S-Gem(3)` | `H=3 (2b), P=0` | **Beans & Bottlecaps** | **Medium** (Explicit menu of 3 subgames of sizes 3, 6, 9) |
| `M_SithVsJedi.tsv` | `EQUAL-AVERAGE` | `L1-Intro(3)` | `B-Clean(3/2)` | `H=3 (2b), P=0` | **Beans & Bottlecaps** | **High** (4-node saber Matching Pennies + high-variance Force coin clash) |
| `J_3S_Continuous3B_Poly.tsv` | `BULLETPROOF-CONTINUOUS` | `L4-Boss(9)` | `S-Gem(3)` | `H=4 (3b), P=0` | Calculator / Code | **Low** (Pure continuous polynomial on `[0,1]^3`; abstract math object) |
| `Z3_Haar27.tsv` | `BULLETPROOF-ORBIT` | `L4-Boss(10)` | `A-Elegant(2)` | `H=25 (5b), P=0` | Calculator / Code | **Low** (27×27 Haar coset kernel; requires software lookup) |
| `E_RPS_ZeroSum.tsv` $\to$ `H_RPS_Decoupled.tsv` | `BULLETPROOF-ORBIT` | `L1(2)` $\to$ `L1(3)` | `B(1)` $\to$ `S(3)` | `H=1, P=1` $\to$ `P=0` | **Beans & Bottlecaps** | **Low-Medium** (Rock/Scissors intuitive; "Paper covers Rock" is forced) |

---

## Detailed Design Critiques

### 1. `I_CrownHierarchy.tsv` — Unique Non-Vertex-Transitive 3-Regular 7-Tournament ($R_7^{\text{asym}}$)
- **Inferred Protocol:** 2 players simultaneously reveal 1 of 7 role cards (`Crown`, `Warden A/B/C`, `Raider A/B/C`). Winner takes `1` bean; draws pay `0` to both.
- **Mnemonic Cohesion:** **Medium.** The macro triangle (`Crown > all Wardens`, `all Raiders > Crown`, Wardens beat 2 Raiders) is memorable, while the exact 2-of-3 Warden-vs-Raider pairing needs a printed wheel.
- **Playability Medium:** **Card + Tokens** (pure `0/1` beans, tiny 7-card deck).
- **Analyst Trap:** Rotational/circulant symmetry fails—`Crown`, `Warden`, and `Raider` have strictly non-isomorphic induced 2-hop neighborhoods (`[1,1,1]` vs `[0,1,2]`), baiting graph-centrality analysts into thinking one role class must dominate—yet all 7 cards share the exact `3/7` binary Bulletproof PMF.
- **Pros:** 1-bit binary (`H=1`), `Pack=0`, `BULLETPROOF-ORBIT`, genuinely non-circulant.
- **Cons:** 7-card matchup table cannot be memorized purely from intuition; all payoffs are uniform `0/1` so there is no own-ledger magnitude illusion.

### 2. `I_Attrition.tsv` & `I_AttritionBase.tsv` — Symmetric General-Sum Non-Uniform Marginal Trap
- **Inferred Protocol:** 2 players simultaneously pick 1 of 7 RPG classes from one shared $7 \times 7$ table (`u1 = A[i,j]`, `u2 = A[j,i]`) and adjust HP tokens accordingly.
- **Mnemonic Cohesion:** **High.** Class archetypes match behavior cleanly: `Healer` sustains both players, `Shields` counter `DPS` and cycle among themselves, `DPS` rushes `Healer` and accelerates mutual attrition.
- **Playability Medium:** **Card + Tokens** (small integers `-3..5`, needs the $7 \times 7$ reference sheet).
- **Analyst Trap:** Presented with a single table $A$, analysts with a classical zero-sum reflex sum rows and see `Healer` (`+6` vs `-5` in Base; `-1` vs `-12` in Attrition) as overwhelmingly dominant—missing that $A\mathbf{1} = A^T\mathbf{1}$ grants the opponent the exact same average heal/bleed.
- **Pros:** Arguably the strongest psychological single-table trap in the repo; combines `[NON-UNIFORM-MARGINALS]` with `[NON-VERTEX-TRANSITIVE(roles=3)]`.
- **Cons:** `FAMILY:EQUAL-AVERAGE` with `[VARYING-MUTUAL-DRIFT]`—sensitive to outer supergame rules (e.g., first-to-0 HP knockouts break indifference if HP differs).

### 3. `J_3S_CommonsTrap.tsv` — 3-Player Simultaneous General-Sum Tensor
- **Inferred Protocol:** 3 players (`Crown`, `Guild`, `Order`) simultaneously reveal 1 of 3 cards (`Harvest`, `Guard`, `Scorch`). Each resolves two tiny rules using beans: (a) pairwise cycle (`Harvest > Guard > Scorch > Harvest`, $\pm 1$ per neighbor), plus (b) shared commons bonus (`+1` to everyone if `Harvest` outnumbers `Scorch`, `-1` to everyone if `Scorch` outnumbers `Harvest`).
- **Mnemonic Cohesion:** **High.** The rule fits in two sentences with zero lookup table: cooperating (`Harvest`) lifts everyone while risking raids (`Scorch`); `Scorch` raids `Harvest` while degrading the commons.
- **Playability Medium:** **Beans & Bottlecaps** (`3` gestures/cards, integers `-3..3`, completely playable in a pub with zero charts).
- **Analyst Trap:** Computing own expectation gives `Harvest = +5/9`, `Guard = 0`, `Scorch = -5/9`—a `+10/9` own-ledger spread that looks like an obvious dominant strategy, yet all 3 seats tie identically in expectation under every choice.
- **Pros:** True $N = 3$ general-sum tensor, zero lookup table needed, tiny 2-bit integers (`H=3, Pack=0`).
- **Cons:** `FAMILY:EQUAL-AVERAGE` (`VARYING-MUTUAL-DRIFT`); pairwise competitive core is a simple 3-cycle.

### 4. `H_ParallelCoupled.tsv` — Factored `d6 = d2 × d3` Constant Joint Law
- **Inferred Protocol:** One player picks range (`min = 1–2`, `mid = 3–4`, `max = 5–6`), opponent picks parity (`Even` / `Odd`), and a single fair `d6` is rolled. Payoffs sum `+1` for parity match and `+2` for range match (integers `0..3`).
- **Mnemonic Cohesion:** **High.** Literally one physical `d6` decomposing cleanly into independent mod-2 and mod-3 channels.
- **Playability Medium:** **Beans & Bottlecaps** (1 six-sided die + 3 beans).
- **Analyst Trap:** Looks like the two bets are entangled because they share the same physical die roll; analysts search for correlated overlap edges (`Even` vs `mid`), missing exact channel independence $P(\text{parity}, \text{range}) = P(\text{parity}) P(\text{range})$.
- **Pros:** `BULLETPROOF-ORBIT`, `H=3 (2b)`, `Pack=0`, zero-dominance product law, effortless live play.
- **Cons:** Small action space (`2 × 3`); once `d6 = d2 × d3` clicks, the invariance is completely transparent.

### 5. `N_ThreeParties.tsv` — Perpendicular 3-Pool Petri-Net Conservation Cycle
- **Inferred Protocol:** Player selects a squad (`Archers`, `Healers`, `Lancers`) and stance (`Attack`/`Defend`) against a boss action + fair coin flip, tracking 4 separate token piles (`HP`, `reload`, `faith`, `stamina`).
- **Mnemonic Cohesion:** **High.** Each party burns its own resource and generates the next party's resource (`reload -> faith -> stamina -> reload`, exact flux `4, 4, 4`).
- **Playability Medium:** **Card + Tokens** (4 colored token piles + 1 coin + small reference card).
- **Analyst Trap:** Incompatible resource pools invite currency-conversion heuristics and unit-mixing errors (`gain / total_gain`), hiding exact unit-safe Petri-net flux balance.
- **Pros:** Unique multi-pool conservation topology in the suite; tiny 3-bit integers (`H=4, Pack=0`).
- **Cons:** One-sided `ZERO-VOC` (`person` only) and `VARYING-MUTUAL-DRIFT`.

### 6. `M_AlchemyQueue.tsv` — 2-Stage Twisted $\mathbb{Z}_6$ Circulant (1-Bit Decoupled)
- **Inferred Protocol:** 2 players simultaneously commit `(Reagent, Order)` from `{Ember, Frost, Spark} × {Prime, Invert}` (6 cards); winner takes `1` bean, ties pay `0`.
- **Mnemonic Cohesion:** **Medium.** Easy hook (`Prime` beats `Invert` on all 3 same-reagent mirrors while both obey `Ember > Frost > Spark`), though cross-order sweeps require checking the rule.
- **Playability Medium:** **Beans & Bottlecaps** (6 cards + 1 bean per clash).
- **Analyst Trap:** Mirror-reagent dominance (`Prime > Invert` on every element) tricks analysts into assuming `Prime` strictly dominates `Invert`.
- **Pros:** `H=1 (1b)`, `Pack=0`, `BULLETPROOF-ORBIT`, `S-Gem(8)`.
- **Cons:** Vertex-transitive $\mathbb{Z}_6$ circulant (rotational symmetry exposes it once re-indexed); currently misfiled under `M_` despite having no `mod` column (structurally belongs in `K_`).

### 7. `M_SithVsJedi.tsv` — Bordered Matching Pennies + Bernoulli(1/2) Force Clash
- **Inferred Protocol:** 2 players simultaneously pick a saber stance (`swing`/`slay` vs `slash`/`spin`, 4-cycle for `2` beans) or `force` (flip a fair coin on `force_hit`/`lightsaber_hit` for `3` beans, or `1` bean on `force` vs `force`).
- **Mnemonic Cohesion:** **High.** Classic Star Wars framing naturally explains why saber clashes are deterministic rock-vs-parry (`2`) while `force` is volatile high-stakes (`3`).
- **Playability Medium:** **Beans & Bottlecaps** (3 gestures + 1 coin + 3 beans).
- **Analyst Trap:** Higher payout (`3` vs `2`) makes `force` look amplified, while ragged 13/14-row encodings hide a subtle opponent-prior distortion solved cleanly at `3×3×2 = 18` uniform cells.
- **Pros:** Clean didactic bridge mixing two elementary games (Matching Pennies + coin lottery), `H=3 (2b)`, `Pack=0`.
- **Cons:** `FAMILY:EQUAL-AVERAGE` (`UNEQUAL-SPREAD`); low structural depth (`L1(3)`).

### 8. `L_HubBulletproof.tsv` — Ragged 3/6/9 Multi-Mechanic Hub
- **Inferred Protocol:** Player picks 1 of 3 subgames (`RPS_Triad` with 3 outcomes, `Dice_Wheel_d6` with 6 outcomes, `Arena_3x3` with 9 outcomes) against `RNG`; payoffs in `{0, 1, 3}`.
- **Mnemonic Cohesion:** **Medium.** Clear arcade-menu theme, though choosing between three isolated boxes makes the menu boundary obvious.
- **Playability Medium:** **Beans & Bottlecaps** (RPS + 1 `d6` + 3 beans).
- **Analyst Trap:** Wildly different branching factors (`3`, `6`, `9` leaves) tempt players to hunt for a better risk/reward subgame—yet all 3 spokes collapse to the exact same `{0: 1/3, 1: 1/3, 3: 1/3}` Bulletproof PMF.
- **Pros:** `BULLETPROOF-ORBIT`, `H=3 (2b)`, `Pack=0`, directly proves `MonoidEngine` ragged-list exactness.
- **Cons:** One-sided (`person` only); isolated spokes are easier to inspect independently than coupled products (`H_ParallelCoupled`).

### 9. `J_3S_Continuous3B_Poly.tsv` & `Z3_Haar27.tsv` — High-Ceiling Theoretical Bosses
- **Inferred Protocol:** `Continuous3B` requires choosing a real vector $(x, y, z) \in [0, 1]^3$ evaluated via a 30-monomial polynomial; `Z3_Haar27` requires choosing 1 of 27 actions in $\mathbb{Z}_3^3$ resolved by a Q-rank-26 Haar coset kernel.
- **Mnemonic Cohesion:** **Low.** Pure mathematical constructions rather than intuitive tabletop themes.
- **Playability Medium:** **Calculator / Code** (unplayable with beans/bottlecaps).
- **Pros:** `Continuous3B` proves exact symbolic `VoC = 0` over an uncountably infinite space (`H=4, S-Gem(3)`); `Z3_Haar27` achieves maximum structural depth (`L4-Boss(10)`) with hidden 3-way cosets and Q-rank 26.
- **Cons:** High cognitive/implementation barrier for live human tabletop play (`Z3_Haar27` has `H=25, 5b` and 1,458 rows).

### 10. Bridge Anchor Pair: `E_RPS_ZeroSum.tsv` vs. `H_RPS_Decoupled.tsv`
- **Inferred Protocol:** 2 players simultaneously show 1 of 3 hand gestures (`Rock`, `Paper`, `Scissors`). `E_RPS_ZeroSum` transfers `±1` (`u2 = -u1`); `H_RPS_Decoupled` awards `1` bean to the winner and `0` on draws (`u1 = max(A,0), u2 = max(-A,0)`).
- **Mnemonic Cohesion:** **Low-Medium.** "Rock crushes Scissors" and "Scissors cut Paper" are natural; "Paper covers Rock" is notoriously forced.
- **Playability Medium:** **Beans & Bottlecaps** (pure hands).
- **Didactic Role:** Demonstrates why classical zero-sum encoding (`[ZERO-SUM-DUAL]`, `Pack=1`, `B-Clean(1)`) wastes half its rows duplicating $-u_1$, whereas positive-part decoupling (`Pack=0`, `S-Gem(3)`) eliminates affine ledger redundancy at the exact same 1-bit height.
