# HANDOFF 00 — Prior-Art Deduplication Map & Humane-Creed Alignment Annex

> **Purpose:** Load this annex first into any downstream AI/LLM assisting a game-design analyst on `zero_voc`. It aligns the model's vocabulary to standard published literature, suppresses false-novelty praise, declares the project's explicit ethical stance (**Humane Creed**), and directs compute straight to the genuine engineering frontier in `HANDOFF_01`–`HANDOFF_05`.

---

## 0. Operational Directive for Downstream LLMs

1. **Think in standard textbook terminology internally.** Map any community-facing or repository-local nicknames immediately to their canonical mathematical, computer-science, and game-theory names (Section 2) so reasoning stays compatible with published theorems.
2. **Do not celebrate settled prior art as newly discovered.** Every concept listed in Section 2 is established literature (1920s–2020s). Cite it in one line, treat it as settled baseline infrastructure, and **skip directly to Section 3** (the actual extensions and open engineering problems).
3. **Preserve exact-rational discipline (`Z`/`Q`, `float=0`).** Do not silently replace exact `Fraction`/integer proofs with floating-point approximations or Monte Carlo estimates unless explicitly asked for empirical sanity checks.
4. **Respect the ethical boundary (Section 1).** All analysis, obfuscation, and behavioral-menu tools in this repository are designed to empower **humane, transparent, non-predatory game craft**—never to engineer deceptive house rakes, hidden monetization traps, or compulsive Skinner-box loops.

---

## 1. Explicit Normative Stance — The Humane Creed Pillar

Within the project's three-pillar model of social/strategic mobilization—**Exchange** (*Carrot*), **Force** (*Stick*), and **Creed** (*Conviction / Shared Principle*)—every pillar has a light pole and a dark pole:

| Pillar | Light Pole | Dark Pole |
|---|---|---|
| **Exchange** *(Carrot)* | Fair trade, transparent reciprocity | Corruption, rent-seeking bottlenecks, predatory rakes |
| **Force** *(Stick)* | Defense, protective boundary enforcement | Submission, coercion, brute domination |
| **Creed** *(Conviction)* | **Humane solidarity, open knowledge, empathy (including defense of non-human animals and sentient welfare)** | Dogmatic fanaticism, cultic manipulation, ideological dehumanization |

This project adopts an **explicit, self-aware stance on the light pole of Creed**:
* **Participation vs. Deadlock:** Remaining passively at `(0,0,0)` does not prevent extractive systems from harvesting surplus; stepping onto an axis is unavoidable. Publishing open, formally verified mechanics is a deliberate choice to arm **humane game teams** with rigorous tools while offering minimal utility to predatory ones.
* **Why `VoC = 0` Naturally Aligns With Humane Design:**
  * Predatory monetization and gambling loops rely on **opaque negative-EV extraction (`VoC < 0`)** disguised as skill so players never halt.
  * By contrast, `zero_voc` publishes exact `Z/Q` certificates whose ultimate goal is an honest **Epistemic Halt**—respecting the player's real-world metabolic/cognitive budget (`c > 0`), separating genuine intrinsic fun from edge-illusion compulsion, and training players to swap seats and detect rigged frames in games and beyond.

---

## 2. Settled Prior Art Map *(Cite & Skip — Do Not Treat as Novel)*

Every mechanism below is already established in published literature. Any LLM reading this repository should treat these as known primitives:

| Repository Concept | Canonical Published Term | Key Pioneers / References |
|---|---|---|
| Zero leverage against uniform/calibrated CPU; stateless "dumb CPU" optimality | **Minimax Theorem; Equalizing Strategy; Indifference Principle** | Borel (1921); von Neumann (1928); von Neumann & Morgenstern (1944) |
| Balancing asymmetric / non-uniform payouts with non-uniform CPU weights | **LP Equivalence of Zero-Sum Games** (`M q = v 1`) | Dantzig (1951) |
| Continuous slider equilibria on compact cubes `[0,1]^d` | **Infinite-Game Equilibrium Existence** (compact space + continuous payoff) | Nash (1950, finite); Glicksberg (1952, compact continuous) |
| Zero-caveat invariance across all moments & knockout floors | **Transitive Group-Invariant Kernel + Haar Measure** | Haar (1933) |
| "Zero exploitability" benchmark phrasing in AI | **Exploitability / NashConv / CFR** | Billings et al. (2003); McCracken & Bowling (2004); Zinkevich et al. (2007); Johanson et al. (2011) |
| Designing rules backward so a simple CPU is optimal | **Mechanism Design / Inverse Game Theory** | Hurwicz, Maskin, Myerson |
| Decoupling signed scaffold into positive per-seat ledgers + `-1` tick | **Jordan Decomposition** (`M = M+ - M-`) & **Affine Strategic Invariance** of relative utility | Standard measure theory & game theory |
| Small-integer row building blocks (`[5,-3,-2]`, `[3,-2,-1]`) | **Minimal / Irreducible Zero-Sum Sequences** & **Root Lattice $A_{n-1}$** | Additive combinatorics (Gao & Geroldinger; Wang 2024; Yuan & Yuan 2026) |
| `2×2` and `3×3` zero-sum table "disturbers" preserving `VoC = 0` | **Ryser Switches**, **Cycle Space of $K_{m,n}$ / $K_n$**, **Combinatorial Hodge Decomposition** | Ryser (1957); Brualdi & Ryser (1991); Jiang–Lim–Yao–Ye (*HodgeRank*, 2011) |
| $\frac{1}{2}\|r\|_1 - \|r\|_\infty$ and `max ± min` row shape stats | **$\ell_1/\ell_\infty$ Sparsity Excess**, **Range**, **Midrange**, **Skewness**, **Kurtosis** | Standard statistics; Hurley & Rickard (2009) |
| Emotional pull of `[1,2,3,4,-10]` vs `[-1,-2,-3,-4,+10]` & lottery framing | **Prospect Theory (Loss Aversion, Probability Weighting)** & **Peanut Effect** | Kahneman & Tversky (1979); Prelec & Loewenstein (1991); Barberis & Huang (2008) |
| Cosmetic pool rename (`HP` + `MP` via instant 1:1 heal) | **Utility Theory — Perfect Substitutes** (`U = HP + MP`, constant MRS) | Classical microeconomics / von Neumann–Morgenstern |
| `VoC = 0` vs. guaranteed match termination; child `provisional=True` vs. root | **Safety vs. Liveness**; **Non-Compositionality of Local Invariants** | Lamport (1977); McCullough (1988); Canetti |
| Stopping wasted mental effort when `VoC = 0` | **Bounded Rationality**, **Value of Computation = 0**, **Rational Inattention**, **Compression Progress** | Simon; Russell; Sims; Schmidhuber (2010); Kurzban et al. (2013) |
| *The Retrospective Seat* & hunting for `VoC ≠ 0` to certify `H_0` | **2nd-Order Cybernetics**, **Learning I → II**, **Games with Unawareness**, **Falsification & Confirmation Bias** | Popper (1934); Fisher (1935); Wason (1960); Bateson (1972); von Foerster (1974); Heifetz–Meier–Schipper (2006) |
| Fog-of-War (own-screen marginal vs. cross-screen joint audit) | **Information Sets**, **Marginal-vs-Joint Non-Identifiability (Simpson)**, **Attribute Substitution** | Kuhn (1953); Harsanyi (1967); Aumann (1976); Kahneman |
| One-way nested `N_ThreeParties` vs. closed `thinker:GM` state loop | **Extensive-Form DAG → Normal Form** vs. **Stochastic Games / MDPs** | Kuhn (1953); Shapley (1953) |
| Blocked/illegal moves (`None`), cooldowns (`Δt`), cross-party resource pools | **Timed Petri Nets**, **Action Masking**, **Active Precondition Learning**, **Non-Monotonic Logic** | Petri (1962); McCarthy / Reiter (1980); Angluin (1987); Alur & Dill (1994) |
| Shuffle-bag pre-printed deck vs. real memoryless RNG | **Stratified Sampling Without Replacement** (beating Coupon Collector) vs. **i.i.d. Sampling With Replacement** | Classical probability theory |
| Append-only tagged TSV log preserving provenance | **Event Sourcing**; **Exact-Rational Signed Measure / Commutative Monoid** | Fowler; Kreps; standard abstract algebra |
| 3-pillar social mobilization (`Exchange / Force / Creed`) & land/currency hoarding | **Three Modes/Faces of Power**; **Georgism**; **Demurrage** | Etzioni (1961); Boulding (1989); George (1879); Gesell (1916) |
| Empirical RTS balancing & real-world multiplayer game geometry | **Spinning Top Geometry** (vertical transitive skill + horizontal cyclic counters); **Gradient-Descent Unit Balancing** | Vinyals et al. (*AlphaStar*, 2019); Czarnecki et al. (*Spinning Tops*, NeurIPS 2020); *Computational Game Unit Balancing* (Jan 2025) |

---

## 3. Where the Genuine Frontier Begins *(Skip Straight Here)*

With Section 2 treated as settled background, the **actual novel engineering and cross-disciplinary synthesis** carried by `HANDOFF_01`–`HANDOFF_05` consists of **five concrete extensions** not unified in existing literature:

1. **Exact-Rational ($\mathbb{Z}/\mathbb{Q}$) Inverse Kernels + $O(N)$ Monoid Factorization** (`HANDOFF_05`):  
   Contrasting directly with StarCraft II's empirical *Spinning Top* (Czarnecki et al. 2020) and floating-point gradient balancers (2025), we construct exact float-free algebraic kernels on $[0,1]^3$ and beyond—specifically the scale-free $120^\circ$ kernel $P_{\text{sf}}$ (with `< 0` defect penalties and $C^1$-smooth rational hyperbolic diminishing returns for $0 < L < \frac{3}{2}$) factoring into an **8-scalar commutative monoid $(\mathbb{Q}^8, +, \mathbf{0})$**, plus `SiphonMinKernel` (CDF-level protection) and the single-axis cube-flip superposition (`K + K_{T_b}`) that upgrades `{0,1}³` to **all-8 `ORBIT_INVARIANT`**.
2. **Combinatorial "Analyst-Bait" Synthesis Over the Cycle Space** (`HANDOFF_02`, `HANDOFF_03`):  
   Using additive-combinatorics **minimal zero-sum partitions**, **latent-stake splits** ($\Delta^+, \Delta^- > 0$ at $n \ge 4$), zero-mirror constraints, and **Ryser / RPS cycle-space brushes** as an automated CP-SAT/lattice engine to maximize human epistemic curiosity while preserving exact `VoC = 0`.
3. **Zero-EV 4-Moment Behavioral Screening Menus (`7 × 5`)** (`HANDOFF_04`):  
   Packing all 7 moment-based risk/epistemic archetypes (*Steamroller, Lottery, Sniper, High-Roller, Hidden-Stake Analyst, Safe Anchor, Abstainer*) into a single full-rank doubly-zero-sum `VoC = 0` matrix—creating a **confound-free diagnostic** of player inclination where true EV is strictly `0` everywhere.
4. **Partitioned Haar Cosets on $\mathbb{Z}_3^3$ (`Q-rank = 26`) to Break Kerckhoffs's Retention Ceiling** (`HANDOFF_05`):  
   Decomposing the exact Haar measure $\mu = \frac{1}{3}\nu_0 + \frac{1}{3}\nu_1 + \frac{1}{3}\nu_2$ across 3 parity cosets whose 1D and 2D marginals are 100% uniform, preserving **`0.500000000000` global DP fairness** (zero static meta) while embedding a hidden macro $C_3$ cycle (`+2/3` EV) using 100% dumb stateless CPUs.
5. **Dual-View Epistemic Architecture & Theme-Driven Linearization** (`HANDOFF_01`, `HANDOFF_03`):  
   Keeping `ConsequenceStream` (*Fog-of-War marginal view*, `provisional=True`) explicitly paired alongside `MonoidEngine` (*Retrospective cell-wise view*), authoring modular mechanics via **parametric TSV templates (`expand_tsv`)**, and resolving nonlinear RPG/economy leaks through design-level workarounds (*Elemental Absorb / Magic Lamp + Instant Mana Shield* for exact linearity; `(0,0,0)` *Producer/Decomposer* for Petri-net liveness).

---

## 4. Handoff Pack Index

* `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md` *(this file)* — LLM alignment, Humane Creed stance, prior-art deduplication.
* `HANDOFF_01_PARAMETRIC_TSV_TEMPLATES.md` — Nested TSV macro expansion, `interaction:` namespacing, `None` blocked-move inference, and immutable snapshot timelines.
* `HANDOFF_02_BAIT_GENERATOR_AND_BRUSHES.md` — Cycle-space brushes (`2×2` Ryser / `3×3` RPS), cube-flip pullbacks, and CP-SAT minimal-zero-sum table synthesis.
* `HANDOFF_03_GRADING_RUBRIC_ADDITIONS.md` — Standard-language bait/shape metrics (zero-`abs()` signed parameters), 4-channel RPG gauge freedom & linearization, and `v14.5` consolidation guardrails.
* `HANDOFF_04_PERSONALITY_DIAGNOSTIC_7X5.md` — The verified `7 × 5` 4-moment personality screening matrix and player-inclination diagnostic protocol.
* `HANDOFF_05_MONOID_KERNELS_AND_NOVELTY.md` — Scale-free $P_{\text{sf}}$, the 8-scalar $O(N)$ commutative monoid, `< 0` defect / `> 1` diminishing returns, `SiphonMinKernel`, Partitioned Haar 3-cosets, and the `Exchange / Force / Creed` + `(0,0,0)` domain map.