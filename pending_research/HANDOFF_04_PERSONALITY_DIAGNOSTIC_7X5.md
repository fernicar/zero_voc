# HANDOFF 04 — The `7 × 5` Zero-EV Personality Diagnostic Matrix (4-Moment Behavioral Screening)

> **Companion to:** `HANDOFF_00_PRIOR_ART_AND_CREED_ANNEX.md` & `HANDOFF_03_GRADING_RUBRIC_ADDITIONS.md`
> **Core Concept:** In ordinary games (`VoC > 0`), player choices confound **mathematical strength** with **psychological inclination**. In a strict `VoC = 0` menu where **every row has exact `EV = 0`**, EV is eliminated as a confound—so a player's choice (and emotional reaction) cleanly diagnoses their behavioral risk/epistemic profile across all **4 statistical moments**.

---

## 1. The Verified `7 × 5` Full-Rank Doubly-Zero-Sum Matrix

Every row and every column sums to **`0`** (mutual `VoC = 0` on both PoVs, exact rational rank `4/4`). Packing opposite-skew rows (`Steamroller -10` and `Lottery +10`) in the same table naturally cancels extreme column variance, while the `[0, 0, 0, 0, 0]` Abstainer row appends for free without disturbing any column sum.

| Row (Personality Archetype) | C1 | C2 | C3 | C4 | C5 | Sum | $S$ | $(\Delta^+, \Delta^-)$ | Span | Bias | Midrange | Std | Skew | Kurt | Win / Draw % |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **1. Steamroller** *(Neg Skew)* | `+2` | `+4` | `+1` | `+3` | **`-10`** | **`0`** | `10` | `(6, 0)` | `14` | **`-6`** | `-3.0` | `5.10` | **`-1.36`** | `3.06` | `80% / 0%` |
| **2. Lottery** *(Pos Skew)* | `-4` | `-1` | `-3` | `-2` | **`+10`** | **`0`** | `10` | `(0, 6)` | `14` | **`+6`** | `+3.0` | `5.10` | **`+1.36`** | `3.06` | `20% / 0%` |
| **3. Sniper** *(Fat-Tail / High Kurt)* | **`+9`** | **`-9`** | `0` | `0` | `0` | **`0`** | `9` | `(0, 0)` | `18` | `0` | `0.0` | `5.69` | `0.00` | **`2.50`** | `20% / 60%` |
| **4. High-Roller** *(Bimodal / Low Kurt)* | `-4` | **`+7`** | **`+6`** | `-5` | `-4` | **`0`** | `13` | `(6, 8)` | `12` | `+2` | `+1.0` | `5.33` | `+0.40` | **`1.20`** | `40% / 0%` |
| **5. Analyst Bait** *(Hidden Stake)* | `-2` | `-2` | `-2` | `+3` | `+3` | **`0`** | `6` | `(3, 4)` | `5` | `+1` | `+0.5` | `2.45` | `+0.41` | `1.17` | `40% / 0%` |
| **6. Safe Anchor** *(Low Variance)* | `-1` | `+1` | `-2` | `+1` | `+1` | **`0`** | `3` | `(2, 1)` | `3` | `-1` | `-0.5` | `1.26` | `-0.59` | `1.56` | `60% / 0%` |
| **7. Abstainer** *(Vital Halt)* | `0` | `0` | `0` | `0` | `0` | **`0`** | `0` | `(0, 0)` | `0` | `0` | `0.0` | `0.00` | `0.00` | `0.00` | `0% / 100%` |
| **Column Sum** | **`0`** | **`0`** | **`0`** | **`0`** | **`0`** | **`0`** | | | | | | | | | |

---

## 2. Diagnostic Mapping: Reading Player Inclination From Moment Selection

Because **Moment 1 (`Mean = 0`)** is identical across all 7 rows, player gravitation directly diagnoses how they weight Moments 2–4 and visual framing:

| Moment / Cue | Chosen Row | Diagnosed Inclination & Cognitive Mechanism |
|---|---|---|
| **Moment 2 = 0** | **Abstainer** | **Rational Inattention / Vital Halt:** Refuses to wager metabolic/attention cost once zero edge is suspected. |
| **Low Moment 2** | **Safe Anchor** | **Classical Risk Aversion (Concave Utility):** Prioritizes tight downside floor (`-2` max loss) over big peaks. |
| **Negative Moment 3 (`Bias = -6`)** | **Steamroller** | **Win-Rate / Consistency Chaser:** Drawn to `80%` win frequency; vulnerable to **Loss-Aversion shock** and **Midrange Illusion** (`-3.0`) when `-10` lands (*"picking up pennies in front of a steamroller"*). |
| **Positive Moment 3 (`Bias = +6`)** | **Lottery** | **Jackpot / Probability-Weighting Chaser:** Overweights rare `+10` spike (*Prospect Theory*, Kahneman & Tversky 1979; *Peanut Effect*, Prelec & Loewenstein 1991; Barberis & Huang 2008). |
| **High Moment 4 (`Kurt = 2.50`)** | **Sniper** | **Climax / Patience Hunter:** Prefers quiet `0` draws (`60%`) punctuated by one decisive `±9` showdown. |
| **Low Moment 4 (`Kurt = 1.20`)** | **High-Roller** | **Constant-Adrenaline Seeker:** Nearly identical `Std` to Sniper (`5.33` vs `5.69`), yet refuses quiet turns—wants heavy swings (`±4` to `±7`) every single turn. |
| **Epistemic Shape ($\Delta^+, \Delta^- > 0$, 0 mirrors)** | **Analyst Bait** | **Pattern / Spreadsheet Hunter:** Suspicious of obvious `±10` traps; drawn to investigate rows where the gross stake `S = 6` never visibly appears and no pairs cancel visually. |

---

## 3. Humane-Creed Debrief Protocol (The Seat-Swap Experiment)

To use this table as an **educational / diagnostic instrument** (rather than a manipulative trap):
1. **Blind Immersion (Pre-Crossing):** Let the player pick freely across `10–15` turns against a uniform `IID_CSPRNG` CPU (`Col 1..5`, `1/5` each) and note which row "felt best" or "felt rigged."
2. **Seat Swap & Inverse Reveal:** Show the full `7 × 5` matrix—specifically highlighting **Steamroller vs. Lottery** (identical Mean `0`, Stake `10`, Std `5.10`, Span `14`, Kurt `3.06`—differing *only* in sign of Skewness) and **Sniper vs. High-Roller** (near-identical Std, differing *only* in Kurtosis).
3. **Retrospective Seat Graduation:** Once the player verifies `sum = 0` on every row and column, contrast this fair `VoC = 0` menu with **actual extractive lotteries** `[-1, ..., -1, +(1 - τ - f)N]` (where house/intermediary cuts make the sum strictly negative)—turning a 5-minute game into a permanent heuristic for spotting skewed frames and hidden rakes.

*(Note on `0 HP` / Knockout Floors: Under single-turn or fixed-turn additive scoring, all 7 rows have exact `VoC = 0`. Under an absorbing `0 HP` barrier, this table is `EQUAL-AVERAGE`, not `ORBIT_INVARIANT`, because Moment 2/3/4 differences create state-dependent survival edges—so keep diagnostic trials on fixed-turn cumulative scoring unless deliberately studying state-dependent tempo control.)*