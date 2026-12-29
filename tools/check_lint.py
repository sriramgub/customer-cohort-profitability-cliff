"""Zero-dependency static lint checker for all repository Python files."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_LEN = 100
SCAN_DIRS = ("src", "tests", "experiments", "tools")


def main() -> int:
    violations: list[str] = []
    file_count = 0

    for dname in SCAN_DIRS:
        base = ROOT / dname
        if not base.exists():
            continue
        for py_file in sorted(base.rglob("*.py")):
            file_count += 1
            rel = py_file.relative_to(ROOT)
            text = py_file.read_text(encoding="utf-8")
            try:
                tree = ast.parse(text, filename=str(rel))
            except SyntaxError as exc:
                violations.append(f"{rel}:{exc.lineno}: syntax error: {exc.msg}")
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.ExceptHandler) and node.type is None:
                    violations.append(f"{rel}:{node.lineno}: bare except clause disallowed")

            is_tpl = py_file.name in {"render_diagrams.py", "build_explorer.py"}
            for idx, line in enumerate(text.splitlines(), start=1):
                if "\t" in line:
                    violations.append(f"{rel}:{idx}: tab character disallowed")
                if line.endswith(" "):
                    violations.append(f"{rel}:{idx}: trailing whitespace")
                if len(line) > MAX_LEN and not is_tpl:
                    violations.append(f"{rel}:{idx}: line exceeds {MAX_LEN} chars ({len(line)})")

    if violations:
        print(f"FAIL: {len(violations)} lint violation(s):")
        for v in violations[:40]:
            print(f"  - {v}")
        return 1

    print(f"PASS: lint clean across {file_count} Python files (<= {MAX_LEN} chars).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
