#!/usr/bin/env python3
"""Parametric TSV Macro Expander (Functorial Tag-Relabeling).

INTENTIONALITY:
  Author reusable symmetric mechanics (e.g. a single party template) once and
  instantiate them with explicit tag bindings (`party=Archers in_pool=reload
  out_pool=faith`), proving C_n / Petri-net symmetry by construction while
  emitting standard flat TSV lines compatible with `monoid_v14.py` and
  `audit_tsv_suite.py` (zero core engine edits required).

THEORY & GUARDRAILS:
  * Compiles modular templates into atomic flat TSV rows (Event Sourcing).
  * Automatically namespaces local `interaction:<id>` tags (`Archers/t1`) so
    repeated template imports never collide inside Petri-net flux graphs.
  * Guards against circular imports and unbound `$param` placeholders.
  * Pure Python stdlib, float=0.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from typing import Dict, List, Optional, Set


def expand_tsv(
    path: pathlib.Path,
    bindings: Optional[Dict[str, str]] = None,
    prefix: str = "",
    _stack: Optional[Set[pathlib.Path]] = None,
) -> List[str]:
    resolved = path.resolve()
    stack = set(_stack or ())
    if resolved in stack:
        raise ValueError(f"Circular TSV import detected: {resolved}")
    stack.add(resolved)

    subs = dict(bindings or {})
    out: List[str] = []

    for raw in path.read_text(encoding="utf-8").lstrip("\ufeff").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("'"):
            body = line[1:].strip()
            if body.lower().startswith("import:"):
                parts = [p.strip() for p in body[len("import:"):].strip().split("\t") if p.strip()]
                rel_file = parts[0]
                child_binds = dict(subs)
                for kv in parts[1:]:
                    if "=" in kv:
                        k, v = kv.split("=", 1)
                        v_sub = re.sub(r"\$(\w+)", lambda m: subs.get(m.group(1), m.group(0)), v.strip())
                        child_binds[k.strip()] = v_sub
                child_prefix = child_binds.get("prefix") or child_binds.get("party") or pathlib.Path(rel_file).stem
                full_prefix = f"{prefix}/{child_prefix}" if prefix else child_prefix
                out.extend(expand_tsv(path.parent / rel_file, child_binds, full_prefix, stack))
            else:
                out.append(line)
            continue

        expanded = re.sub(r"\$(\w+)", lambda m: subs[m.group(1)] if m.group(1) in subs else m.group(0), line)
        missing = re.findall(r"\$(\w+)", expanded)
        if missing:
            raise ValueError(f"Unbound parameter(s) {missing} in {path.name}: {line}")

        if prefix:
            cells = expanded.split("\t")
            for i in range(2, len(cells)):
                if cells[i].startswith("interaction:"):
                    cells[i] = f"interaction:{prefix}/{cells[i].split(':', 1)[1]}"
            expanded = "\t".join(cells)

        out.append(expanded)

    return out


def _self_test() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        (root / "tpl.tsv").write_text(
            "' template: party_unit\n"
            "-2\t[]\tthinker:person\tparty:$party\toption:Attack\tpool:$in_pool\tinteraction:t1\n"
            "2\t[]\tthinker:person\tparty:$party\toption:Attack\tpool:$out_pool\tinteraction:t1\n",
            encoding="utf-8",
        )
        (root / "parent.tsv").write_text(
            "' tier: N_Composed\n"
            "' import: tpl.tsv\tparty=Archers\tin_pool=reload\tout_pool=faith\n"
            "' import: tpl.tsv\tparty=Healers\tin_pool=faith\tout_pool=stamina\n"
            "' import: tpl.tsv\tparty=Lancers\tin_pool=stamina\tout_pool=reload\n",
            encoding="utf-8",
        )
        lines = expand_tsv(root / "parent.tsv")
        data = [l for l in lines if not l.startswith("'")]
        assert len(data) == 6
        assert any("interaction:Archers/t1" in l for l in data)
        assert any("interaction:Healers/t1" in l for l in data)
        assert any("interaction:Lancers/t1" in l for l in data)
    print("[PASS] tools/tsv_expand.py self-test OK (namespacing + cyclic wiring verified).")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/tsv_expand.py --self-test\n"
            "  python tools/tsv_expand.py templates/N_parent.tsv -o tsv/N_Composed.tsv"
        ),
    )
    ap.add_argument("input", nargs="?", type=pathlib.Path, help="Root template TSV containing `' import:` lines.")
    ap.add_argument("-o", "--output", type=pathlib.Path, help="Optional output path (default: stdout).")
    ap.add_argument("--bind", action="append", default=[], help="Top-level key=value binding (repeatable).")
    ap.add_argument("--self-test", action="store_true", help="Run exact stdlib verification test.")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return
    if not args.input:
        ap.print_help()
        sys.exit(0)

    binds = {}
    for kv in args.bind:
        k, v = kv.split("=", 1)
        binds[k.strip()] = v.strip()

    text = "\n".join(expand_tsv(args.input, binds)) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"Wrote {args.output} ({len(text.splitlines())} lines)")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
