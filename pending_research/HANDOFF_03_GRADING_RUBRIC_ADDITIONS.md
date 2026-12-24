<!-- TARGET: pending_research/HANDOFF_03_GRADING_RUBRIC_ADDITIONS.md -->
# HANDOFF 03 — Standard-Language Grading Additions (Zero-`abs()` Bait Metrics & RPG Linearization Notes)

> **Companion to:** `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md` & `GALLERY.md` Section 7 *(Linearity & Gauge-Splitting Toolkit — not repeated here)*
> **Implemented CLI Tool:** `python tools/bait_lab.py --help`

---

## 1. Deterministic Row/Column Bait Invariants (Exact `Z`/`Q`, Zero `abs()`)
Computed per row/column of any verified `VoC = 0` matrix via `tools/bait_lab.py:audit_row` from three signed primitives — Gross Stake $S = \sum_{r_i>0} r_i$, Reward Spike $M^+ = \max(r)$, Punishment Spike $M^- = \min(r) \le 0$:

| Metric | Exact Formula | Standard Name | Grading Meaning |
|---|---|---|---|
| **Positive / Negative Splits** | $\Delta^+ = S - M^+$, $\Delta^- = S + M^-$ | Win / Loss Dispersion | Non-peak mass hiding behind extreme endpoints |
| **Latent-Stake Index** | $\Delta_{\min} = \min(\Delta^+, \Delta^-)$ | $\ell_1$–$\ell_\infty$ Excess | `> 0` *(strictly $n \ge 4$)* proves stake $S$ never appears visually on either side |
| **Peak-to-Peak Span** | $W = M^+ - M^-$ | Statistical Range | Visual extreme width at fixed stake $S$ |
| **Signed Peak Bias** | $B = M^+ + M^- = \Delta^- - \Delta^+$ | $2 \times \text{Midrange}$ | Drives the **Midrange Illusion** ($\frac{B}{2}$ vs true mean `0`): `B << 0` feels punishment-rigged; `B >> 0` feels jackpot-loaded |
| **Zero & Mirror Leakage** | count of `0`s; count of $r_i + r_j = 0$ | Dead / Mirror Density | `0` eliminates trivial visual cancellation |
| **Minimal Zero-Sum Ratio** | fraction of irreducible rows/cols | Minimal Zero-Sum | No proper non-empty subset sums to `0` |
| **Exact Moments & Rank** | $\mu_2$, $\mu_3$, $\kappa = \mu_4/\mu_2^2 \in \mathbb{Q}$, $\operatorname{rank}_{\mathbb{Q}} / (\min(m,n)-1)$ | Variance, Skew, Kurtosis, Rank | Separates Sniper (high $\kappa$) from High-Roller (low $\kappa$) at equal $\mu_2$; guarantees zero redundant options |

## 2. Extension to `GALLERY.md` Section 7 — Clamped-Armor Jensen Leak & Theme-Driven Linearization
While `GALLERY.md` Section 7 already covers additive gauge splitting $(u_1 + M, u_2 + M)$ (`J_SpaceFrontier6`), RPG implementations splitting net payoff into 4 combat channels $(W_A - R_B) - (W_B - R_A)$ face a specific nonlinear failure mode:
* **Clamped-Armor Trap:** Introducing $\max(0, W - R)$ creates convexity and leaks `VoC > 0` via **Jensen's Inequality** (spiky weapons beat flat weapons of identical mean against positive armor).
* **Three Verified Repairs:**
  1. **Glancing-Hit Floor ($W \ge R$ everywhere, $B_0 \ge 1$):** Clamping never fires; preserves both linearity and finite termination (`Liveness`).
  2. **Theme-Driven Linearization (*Elemental Absorb / Magic Lamp + Instant Mana Shield*):** Replace `max(0, ·)` with 1:1 excess conversion (`R - W > 0` $\to$ HP heal or MP charge with instant 1:1 `MP → HP` auto-heal, `death iff HP + MP ≤ 0`). Mechanically enforces **Perfect Substitutes** ($U = \text{HP} + \text{MP}$) with zero leak, provided `MP` carries no asymmetric extra utility or separate cap.
  3. **Haar-Orbit Closure:** Inside a transitive $G$-invariant Haar kernel (`Z3_Haar27`), even clamped $D(\Delta) = \max(0, W(\Delta) - R(\Delta))$ preserves `ORBIT_INVARIANT`.

## 3. Three-Axis Scope Stamp (`v14.5` Rubric Discipline)
Keep qualitative bait scores strictly outside the deterministic invariant columns of `GALLERY.md`, and always stamp:
1. **`view`:** `marginal_fog_of_war` (`ConsequenceStream`, `provisional=True`) vs. `joint_retrospective` (`MonoidEngine`).
2. **`invariance_class`:** `ORBIT_INVARIANT` (survives knockout floors) vs. `EQUAL-AVERAGE` (wrapper-sensitive under absorbing barriers).
3. **`scope_hierarchy`:** `child_local (provisional=True)` vs. `root_supergame` (plus dual-scope `global_haar_mix` vs. `faction_k_conditioned` for Partitioned Haar).
