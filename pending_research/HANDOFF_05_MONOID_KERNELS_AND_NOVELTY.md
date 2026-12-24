<!-- TARGET: pending_research/HANDOFF_05_MONOID_KERNELS_AND_NOVELTY.md -->
# HANDOFF 05 — Exact-Rational Kernels, 8-Scalar $O(N)$ Monoid, Partitioned Haar & Domain Maps Manual

> **Companion to:** `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md`
> **Implemented CLI Tools:** `python tools/monoid8_kernel.py --help` · `kernels_v14.py` (`Z3CubedHaarKernel`, `IntegerSlider3DKernel`, `SiphonMinKernel`, `Asymmetric3SCirculation`)
> **Benchmark Contrast:** Contrasts directly with StarCraft II's empirical, patch-tuned **Spinning Top** (Czarnecki et al., NeurIPS 2020) and floating-point gradient balancing (2025): all kernels below satisfy exact `Z`/`Q` `VoC = 0` by algebraic construction (`float=0`).

---

## 1. Scale-Free $120^\circ$ Exact-Rational Kernel ($P_{\text{sf}}$) & 3-Regime Transfer
For raw stats $v = (a,b,c) \in \mathbb{Q}^3$ with cycle **`A > B > C > A`** and asymptote headroom $0 < L < \frac{3}{2}$ (default $L = \frac{1}{3}$, hard asymptote $\frac{4}{3}$):
* **3-Regime Transfer $\phi(x)$:** `< 0` $\to$ `0` (broken defect, blocking the negative-stat superpower bug); `[0,1]` $\to$ `x` (normal linear range); `> 1` $\to 1 + \frac{L(x-1)}{L+(x-1)}$ ($C^1$-smooth rational hyperbolic diminishing returns, strictly concave at $x=1^+$ iff $0 < L < \frac{3}{2}$).
* **Explicit Defect Penalty:** $\delta(v) = \min(0,a) + \min(0,b) + \min(0,c) \le 0$.
* **Scale-Free Kernel:** $P_{\text{sf}}(u_1, u_2) = \frac{1}{6}\,C(u_1,u_2)\,[(d_a-d_b)^2+(d_b-d_c)^2+(d_c-d_a)^2]$ with $U(v_1,v_2) = P_{\text{sf}}(\phi(v_1),\phi(v_2)) + \delta(v_1) - \delta(v_2)$.
* **Verified Properties:** Zero sign-flip bugs anywhere in $\mathbb{R}^3$; exact `0, ±1/3, ±1` on saturated corners; exact `VoC = 0` over the entire healthy orthant $[0,\infty)^3$ (including `> 1` overloads); strict `EV = δ(v_1) < 0` on any defect; catches equal-mean antipodal mixes for `+1/3`.

## 2. Exact $O(N)$ Commutative Monoid Factorization (`tools/monoid8_kernel.py`)
Using pure-rational deviatoric coordinates $x = 2u_a - u_b - u_c$, $y = u_b - u_c$, $r^2 = x^2 + 3y^2$, $P_{\text{sf}}$ factors through an **8-scalar additive commutative monoid** $\Phi : \mathbb{Q}^3 \to (\mathbb{Q}^8, +, \mathbf{0})$:
$$\Phi(v) = \big(1,\; \delta(v),\; x,\; y,\; x^2 - 3y^2,\; 2xy,\; r^2 x,\; r^2 y\big).$$
* **World Merge ($O(N)$, zero subtraction in fold):** $M(G_1 \cup G_2) = M(G_1) + M(G_2)$.
* **Exact $O(1)$ Readout:** $U_i(v_i; M) = \frac{1}{24}[r_i^2(x_i m_2 - y_i m_1) + (x_i m_6 - y_i m_5) + 2x_i y_i m_3 + (3y_i^2 - x_i^2)m_4] + (N\delta_i - D_{\text{def}})$.
* **1-Line $N$-Player `VoC = 0` Proof:** Any symmetric/uniform field collapses to $(N, 0, 0, 0, 0, 0, 0, 0)$, giving $\mathbb{E}[U_i] = N\delta_i$ (`0` for all healthy vectors) and guaranteeing a `0` anti-collusion floor for balanced $(c,c,c)$ or uniform play against an $(N-1)$-vs-$1$ coalition.

## 3. Complementary Kernels Already Live in `kernels_v14.py`
* **`SiphonMinKernel` & `Triple-Siphon`:** 2P $u_{\min} = \sum_{\text{cyc}}[\min(v_{1,i},v_{2,i+1}) - \min(v_{2,i},v_{1,i+1})] \in [-1,1]$ has exact vulnerability $\max(v_1)-\min(v_1)$ and enforces **CDF-level equalizing** (catching equal-mean mixes missed by bilinear RPS). 3P `Triple-Siphon` is genuinely non-pairwise with exact `VoC = 0` via $x - x^2 + \frac{x^3}{3}$ and active kingmaking.
* **Partitioned Haar Cosets (`Z3CubedHaarKernel`, `Q-rank = 26`):** Partitioning $\mathbb{Z}_3^3$ into 3 parity cosets $w+s+m \equiv c \pmod 3$ yields dual-scope certificates: `global_haar_mix` ($\frac{1}{3}\sum \nu_c = \mu$, **`0.500000000000` DP**, zero static META) vs. `faction_k_conditioned` (uniform 1D & 2D marginals hiding a macro $C_3$ cycle with exact **`EV = +2/3`** using 100% stateless CPUs).

## 4. Polytope Domain Maps (Two Formal Semantic Laws)
Every theme mapped onto $[0,1]^3$ obeys **Same-Domain $C_3$-Equivariance** and the **Monotonic Load Law** ($z = a+b+c$ scales footprint from `(0,0,0)` to `(1,1,1)`):
* **Socio-Historical / Approach-to-Adversity (`Exchange > Force > Creed > Exchange`):** `(0,0,0)` **Farmers / Primary Producers** (basal fuel/decomposer keeping global Petri-net liveness while allowing local faction deadlocks) $\to$ `(0.5,0.5,0.5)` **Free City** $\to$ `(1,1,1)` **Total Leviathan**; 6 vertices = *Merchant Syndicate, Mercenary Cartel, Warlord, Crusader, Order/Academy, Technocratic Guild*. Regimes: `<0` *Bankrupt / Disarmed / Anomie*; `0..1` *Trade / Arms / Idealism*; `>1` *Corruption / Exhausted Brutality / Fanaticism*.
* **Space-Combat Skins:** Frontier Ecology (`Law > Illicit > Trade > Law`, reverse trophic loop `Cargo → Danger → Safe Lanes → Cargo`, live in `J_SpaceFrontier6.tsv`) and Tactical Ship Reactor (`Speed > Weapons > Shields > Speed`).
