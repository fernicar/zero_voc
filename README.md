# zero-voc (v14)

**Exact-Rational Verification of Zero Value of Computation ($\text{VoC} = 0$) & Equalizing Decision Spaces.**

Pure Python standard library (`int` and `fractions.Fraction` only — zero IEEE 754 floats in the kernel, zero third-party dependencies).

## Quickstart
```bash
python -m unittest -v test_v14.py
```

## Contents
- `SPEC_v14.md` — Two-part thesis (`[THEOREM]` vs `[BOLD CONJECTURE]` vs `[OPEN GAPS]`), open-world defeasible certification, and randomizer/adversary contracts.
- `SPARRING_DIFF.md` — Dual-model diff log (Rows 1–10) recording verified guardrails and upgrades.
- `stream_v14.py` — `ConsequenceStream` (`<<`), exact-rational `StatCell` streaming monoids ($O(\text{unique states})$ RAM), order-independent TSV ingestion, and unified Rank-$k$ roll-up `measure(dim, collapse=...)`.
- `audit_v14.py` — Pure-`Fraction` orthogonal $\Sigma/\Delta$ bimatrix dissector (`exact_rank`, `exact_gram_charpoly`, `sign_topology`), supergame parent-wrapping defeasibility (`audit_supergame`), interaction-aligned net-diff dominance, unit-safe branch Petri-net incidence (Floyd iff out-degree $\le 1$, else DFS), and exact channel independence (`d6 = d2 × d3`).
- `kernels_v14.py` — Four verified pure-integer kernels (`Z3CubedHaarKernel` + 3-coset faction partition, 3-line `IntegerSlider3DKernel`, `SiphonMinKernel`, and `Asymmetric3SCirculation`).
- `test_v14.py` — Exhaustive exact-rational verification suite.
