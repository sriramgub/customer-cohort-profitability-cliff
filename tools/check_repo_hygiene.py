"""Repository hygiene, zero-em-dash, CSS path, and dual-publish verification."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTS = {
    ".py",
    ".md",
    ".yml",
    ".yaml",
    ".json",
    ".sql",
    ".sh",
    ".bat",
    ".html",
    ".css",
    ".txt",
    ".toml",
}


def main() -> int:
    errors: list[str] = []

    required_files = [
        "README.md",
        "CHANGELOG.md",
        "LICENSE",
        "Makefile",
        "verify.bat",
        "Dockerfile",
        ".nojekyll",
        "docs/.nojekyll",
        "index.html",
        "styles.css",
        "docs/index.html",
        "docs/styles.css",
        "docs/bg-dusty-lavender.jpg",
        "docs/banner.svg",
        "docs/architecture.svg",
        "docs/metrics.json",
        "docs/demo/demo.gif",
        "docs/demo/demo.mp4",
        "docs/demo/manifest.json",
        "assets/social-preview.png",
        "sql/cohort_cliff_schema.sql",
        "config/policy.json",
        "data/cohorts_v1.json",
        "data/cohorts_v2.json",
        ".github/workflows/ci.yml",
    ]
    for rel in required_files:
        if not (ROOT / rel).exists():
            errors.append(f"Missing required file: {rel}")

    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and p.suffix in TEXT_EXTS:
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if "\u2014" in txt:
                errors.append(f"Em dash found in {p.relative_to(ROOT)}")

    readme_p = ROOT / "README.md"
    if readme_p.exists():
        top = "\n".join(readme_p.read_text(encoding="utf-8").splitlines()[:35])
        if re.search(r"#[0-9A-Fa-f]{6}\b", top):
            errors.append("Hex color code found in top 35 lines of README.md")

    for css_rel, base_dir in (("styles.css", ROOT), ("docs/styles.css", ROOT / "docs")):
        css_p = ROOT / css_rel
        if css_p.exists():
            css_txt = css_p.read_text(encoding="utf-8")
            for match in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', css_txt):
                if match.startswith(("http://", "https://", "data:")):
                    continue
                if not (base_dir / match).exists():
                    errors.append(f"Broken CSS url({match}) in {css_rel}")

    ci_p = ROOT / ".github" / "workflows" / "ci.yml"
    if ci_p.exists() and yaml is not None:
        try:
            yaml.safe_load(ci_p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid YAML in .github/workflows/ci.yml: {exc}")

    if errors:
        print(f"FAIL: {len(errors)} hygiene error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("PASS: repository hygiene, zero-em-dash, CSS paths, and dual-publish checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
