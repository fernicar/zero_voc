<!-- TARGET: pending_research/HANDOFF_01_PARAMETRIC_TSV_TEMPLATES.md -->
# HANDOFF 01 — Dual-View Epistemic Contract, Blocked-Move Inference & Parametric TSV Manual

> **Companion to:** `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md`
> **Implemented CLI Tools:** `python tools/tsv_expand.py --help` · `python tools/gm_loop.py --help` · `python tools/catalog.py --test-all`
> **Guardrail Compliance:** Preserves frozen `monoid_v14.py` / `audit_v14.py` / `kernels_v14.py` (`SYSTEM_PROMPT_v14.3.md` Rule 2: zero `__sub__` in core monoid cells; `float=0`).

---

## 1. Dual-View Epistemic Contract (Do Not Merge in `v14.5`)
* **Fog-of-War / Pre-Crossing View (`stream_v14.py` — `ConsequenceStream`):** Intentionally drops `interaction` IDs to run in $O(\text{unique states})$ RAM, capturing single-screen marginal cues (`view="marginal_fog_of_war"`, `provisional=True`).
* **Retrospective / Post-Crossing View (`monoid_v14.py` + `audit_v14.py`):** Retains interaction alignment across screens to certify true joint `VoC_root`, dominance cycles, Petri-net flux, and supergame defeasibility (`view="joint_retrospective"`).
* **Safe `v14.5` Deduplication Scope:** Consolidate only shared low-level primitives (one exact-rational TSV parser, one Tarjan/Johnson/Floyd cycle helper, one `audit_supergame`/Petri-net core, and optional frozen `StatCell` snapshots); never collapse `ConsequenceStream` into `MonoidEngine`.

## 2. Append-Only Live Snapshots & Didactic Shuffle-Bag Contract
* **Immutability Without Freezing Play (`tools/gm_loop.py` — `FrozenStatCell`):** Keep live streams appendable while replacing slot references to immutable `@dataclass(frozen=True)` cells (no `__sub__`, value-based `==`/`hash()`). Every per-turn query (`turns 1..9`) returns a read-only snapshot carrying `coverage`, `provisional=(coverage < 1)`, and `observed_spread`—preserving an uncorrupted convergence timeline.
* **Randomizer Contracts (`SPEC_v14.md` Law 3):**
  * `HYPERGEOMETRIC_DIDACTIC` *(pre-printed deck per option, sampling without replacement)*: Guarantees exact `9`-turn RPS completion (beating the `16.5`-turn systematic / `25.5`-turn dual-uniform Coupon Collector average) to teach *The Retrospective Seat*. Vulnerable to card-counting; strictly a tutorial clutch.
  * `IID_CSPRNG` *(memoryless sampling with replacement)*: Mandatory for actual unexploitable play.

## 3. Illegal Moves, Cooldowns & Cross-Party Pools Without Fake Branches
* **Action Masking (Timed Petri Nets):** Never represent depleted resources (`faith == 0`, `gas == 0`) as a fake 3rd choice branch. Mask disabled transitions out of $\mathcal{A}(s)$ and log rejected attempts as `outcome = None` (`absent_count`) with `status:blocked`. Deadlock is $\mathcal{A}(s) = \emptyset$.
* **Empirical Rule Discovery (`python tools/gm_loop.py --infer-tsv <log.tsv>`):** Purely from raw TSV logs (no rulebook supplied), waiting probes separate **Timed Cooldowns** (unlocks after constant interaction delta $\Delta t = C$ with no causal helper) from **Cross-Party Resource Locks** (wait falsified; identifies exact upstream causal refillers such as `Archer_Attack -> +faith -> Healer_Attack`). All inferred guards remain `provisional=True`.

## 4. Parametric TSV Composition (`python tools/tsv_expand.py --help`)
* **Intentionality:** Author reusable symmetric units once (`$party`, `$in_pool`, `$out_pool`) and wire them in a parent composition TSV (`' import: tpl.tsv	party=Archers...`), proving $C_n$ symmetry and closed Petri-net loops by construction while compiling to standard flat TSV lines for `audit_tsv_suite.py`.
* **Built-In Guardrails:** Automatic `interaction:<prefix>/<id>` namespacing (preventing multi-import interaction collisions), circular-import cycle detection, and strict unbound-`$param` rejection.
