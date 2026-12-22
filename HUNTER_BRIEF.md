# zero_voc — Mechanic Hunter Brief

## Mission
Hunt, invent, and polish playable, deceptive game mechanics where the empirical payoff table leaves an analyst with **Zero Value of Computation (VoC = 0)**.

## Two Valid Families (Both Are Real zero-VoC Mechanics)
1. **Equal-Average (`FAMILY:EQUAL-AVERAGE`):** Every option breaks even on average against the opponent under the table's declared scoring. Never invent outside rules to disqualify one.
2. **Bulletproof Same-Distribution (`FAMILY:BULLETPROOF-ORBIT`):** Every option produces the exact same full spread of outcomes — zero escape hatches for any analyst.

## Working Rules
- **Verify through the repo CLI only:** Always run `python audit_tsv_suite.py` and `python -m unittest discover -v` locally. Never ad-lib outside rules in a scratchpad to override the engine.
- **Keep the engine frozen** unless a concrete bug blocks a new mechanic. Focus session time on designing and checking new `.tsv` mechanics.
- **Plain English first:** Explain why a mechanic feels tempting to calculate and why it still collapses to `VoC = 0` before showing exact fractions.
