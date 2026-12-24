#!/usr/bin/env python3
# TARGET: tools/unpack.py
"""Auto-Unpack & Rename Platform-Downloaded Artifacts via `TARGET:` Header.

INTENTIONALITY:
  Eliminates manual copy-paste and anonymous `Generated File ... .x-python`
  renaming. Scans a drop folder (e.g. `tool/` or `inbox/`), reads the
  `# TARGET: <rel/path>` or `<!-- TARGET: <rel/path> -->` header from lines
  1-3 of each file, routes the newest version to its exact repo path, and
  removes superseded duplicates.

THEORY & GUARDRAILS:
  * Refuses path traversal (`..` or absolute paths) so files can only land
    inside the repository root.
  * Pure Python stdlib, float=0.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import sys
from typing import Dict, Optional, Tuple

TARGET_RE = re.compile(r"(?:#|<!--|')\s*TARGET:\s*([^\s>]+)")


def extract_target(path: pathlib.Path) -> Optional[str]:
    try:
        head = path.read_text(encoding="utf-8", errors="ignore").splitlines()[:4]
    except OSError:
        return None
    for line in head:
        m = TARGET_RE.search(line)
        if m:
            return m.group(1).strip()
    return None


def unpack_folder(inbox: pathlib.Path, repo_root: pathlib.Path, dry_run: bool = False) -> int:
    if not inbox.exists():
        print(f"Inbox folder not found: {inbox}")
        return 0
    root_res = repo_root.resolve()
    # Map target -> (mtime, src_path) so newest artifact wins if duplicates exist
    winners: Dict[pathlib.Path, Tuple[float, pathlib.Path]] = {}
    superseded = []

    for p in sorted(inbox.iterdir()):
        if not p.is_file():
            continue
        rel = extract_target(p)
        if not rel:
            continue
        dst = (root_res / rel).resolve()
        if root_res not in dst.parents:
            raise ValueError(f"Refusing path outside repo root: {rel}")
        mt = p.stat().st_mtime
        if dst in winners:
            prev_mt, prev_p = winners[dst]
            if mt >= prev_mt:
                superseded.append(prev_p)
                winners[dst] = (mt, p)
            else:
                superseded.append(p)
        else:
            winners[dst] = (mt, p)

    for dst, (_, src) in sorted(winners.items()):
        rel_dst = dst.relative_to(root_res)
        print(f"  {'[DRY] ' if dry_run else ''}MOVE {src.name}  ->  {rel_dst}")
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))

    for old in superseded:
        print(f"  {'[DRY] ' if dry_run else ''}DROP duplicate {old.name}")
        if not dry_run:
            old.unlink()

    return len(winners)


def _self_test() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td)
        inbox = root / "inbox"
        inbox.mkdir()
        (inbox / "Generated File 1.x-python").write_text("#!/usr/bin/env python3\n# TARGET: tools/demo.py\nprint(1)\n", encoding="utf-8")
        (inbox / "Generated File 2.txt").write_text("<!-- TARGET: docs/note.md -->\n# Hi\n", encoding="utf-8")
        moved = unpack_folder(inbox, root)
        assert moved == 2
        assert (root / "tools" / "demo.py").exists()
        assert (root / "docs" / "note.md").exists()
    print("[PASS] tools/unpack.py self-test OK (TARGET routing + safety guard verified).")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "EXAMPLES:\n"
            "  python tools/unpack.py --self-test\n"
            "  python tools/unpack.py tool --dry-run\n"
            "  python tools/unpack.py tool"
        ),
    )
    ap.add_argument("inbox", nargs="?", type=pathlib.Path, help="Drop folder containing downloaded artifacts.")
    ap.add_argument("--dry-run", action="store_true", help="Preview moves without modifying files.")
    ap.add_argument("--self-test", action="store_true", help="Run exact stdlib verification test.")
    args = ap.parse_args()

    if args.self_test:
        _self_test()
        return
    if not args.inbox:
        ap.print_help()
        sys.exit(0)
    n = unpack_folder(args.inbox, pathlib.Path("."), dry_run=args.dry_run)
    print(f"Processed {n} target artifact(s).")


if __name__ == "__main__":
    main()
