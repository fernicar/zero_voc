#!/usr/bin/env python3
# TARGET: tools/catalog.py
"""Master Discovery Index & Self-Test Runner for `zero_voc/tools/`.

INTENTIONALITY:
  Allows any new LLM or human session to discover every auxiliary tool, its
  theory/intentionality, exact AST float=0 compliance, and CLI usage in ONE
  compact command (`python tools/catalog.py`) without loading raw code.

THEORY & GUARDRAILS:
  * Parses `tools/*.py` via Python AST (zero import side effects) and counts
    actual `float(...)` AST calls (no string-literal false positives).
  * Keeps core `monoid_v14.py` / `audit_v14.py` / `kernels_v14.py` frozen per
    HUNTER_BRIEF.md and SYSTEM_PROMPT_v14.3.md Rule 2.
"""

from __future__ import annotations

import argparse
import ast
import pathlib
import subprocess
import sys


def _count_float_calls(tree: ast.AST) -> int:
    return sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "float"
    )


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/catalog.py              # 1-screen manual index for new sessions\n"
            "  python tools/catalog.py --test-all   # run --self-test on every tool"
        ),
    )
    ap.add_argument("--test-all", action="store_true", help="Run --self-test on every tool script.")
    args = ap.parse_args()

    here = pathlib.Path(__file__).resolve().parent
    scripts = sorted(p for p in here.glob("*.py") if p.name != "__init__.py")

    print("=== zero_voc/tools/ — Self-Documenting Toolkit Index ===")
    failures = 0
    for p in scripts:
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        doc = (ast.get_docstring(tree) or "").strip()
        lines = doc.splitlines()
        summary = lines[0] if lines else "(no summary)"
        fl = _count_float_calls(tree)
        print(f"\n[{p.name}] ({len(src.splitlines())}L | float={fl}) — {summary}")
        in_intent = False
        for line in lines[1:]:
            s = line.strip()
            if s == "INTENTIONALITY:":
                in_intent = True
                continue
            if s.startswith("THEORY"):
                in_intent = False
                continue
            if in_intent and s:
                print(f"  {s}")
        print(f"  CLI: python tools/{p.name} --help")

        if args.test_all and p.name != "catalog.py":
            res = subprocess.run([sys.executable, str(p), "--self-test"], text=True, capture_output=True)
            out_txt = (res.stdout or res.stderr).strip()
            print(f"  {out_txt}")
            if res.returncode != 0:
                failures += 1

    if args.test_all:
        print(f"\n=== Toolkit Self-Test Summary: {'ALL PASSED' if failures == 0 else f'{failures} FAILED'} ===")
        sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
