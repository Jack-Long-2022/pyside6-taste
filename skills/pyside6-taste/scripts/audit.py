#!/usr/bin/env python3
"""Deterministic checks for the pyside6-taste GUI contract.

Run from the project root. The point is to turn subjective 'looks off'
feedback into checks that fail without a human having to spot them.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
STYLES = ("fluent", "industrial")
DEFAULT_STYLE = "fluent"


def style_tokens(style: str) -> Path:
    return SKILL_DIR / "tokens" / f"{style}.json"
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
RGB_RE = re.compile(r"\brgba?\s*\(")
FONT_PX_RE = re.compile(r"font-size\s*:\s*\d+(?:\.\d+)?px", re.IGNORECASE)
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "pyside6-taste"}

issues: list[tuple[str, str]] = []


def fail(code: str, message: str) -> None:
    issues.append(("FAIL", f"{code}: {message}"))


def warn(code: str, message: str) -> None:
    issues.append(("WARN", f"{code}: {message}"))


def luminance(value: str) -> float:
    channels = [int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)]

    def linear(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def scan_sources(root: Path) -> None:
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in {".py", ".qss"}:
            continue
        if any(part in SKIP_DIRS for part in path.parts) or path.name == "theme.qss":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root)
        for line_no, line in enumerate(text.splitlines(), 1):
            if HEX_RE.search(line) or RGB_RE.search(line):
                fail("HARDCODE_COLOR", f"{rel}:{line_no} literal colour outside tokens")
            if FONT_PX_RE.search(line):
                fail("FONT_SIZE_LITERAL", f"{rel}:{line_no} font-size px outside tokens")


def check_tokens(data: dict) -> None:
    color = data["color"]
    pairs = [
        ("CONTRAST_PRIMARY", color["text.primary"], color["surface"], 4.5),
        ("CONTRAST_SECONDARY", color["text.secondary"], color["panel.bg"], 4.5),
        ("CONTRAST_MUTED", color["text.muted"], color["surface"], 4.5),
        ("CONTRAST_SELECTION", color["surface"], color["accent.selection"], 3.0),
    ]
    for code, fg, bg, minimum in pairs:
        ratio = contrast(fg, bg)
        if ratio < minimum:
            fail(code, f"{ratio:.2f}:1 below {minimum}:1 ({fg} on {bg})")

    geometry = data["geometry"]
    for key, minimum in (("row.height", 18), ("button.height.toolbar", 24), ("button.height.dialog", 24)):
        if geometry[key] < minimum:
            fail("DENSITY", f"{key}={geometry[key]} below {minimum}px")
    # 圆角上限随方案走：工业风 ≤4px（CANoe 直角基准），Fluent ≤12px。token meta 可覆盖。
    constraints = data.get("meta", {}).get("audit_constraints", {})
    radius_max = constraints.get("radius_md_max", 12)
    if geometry["radius.md"] > radius_max:
        fail("RADIUS", f"radius.md={geometry['radius.md']} exceeds {radius_max} for this style")

    for component in data.get("components", []):
        raw = " ".join(str(v) for v in component["props"].values())
        if "qlineargradient" in raw and component["selector"] != "QDockWidget::title":
            fail("GRADIENT_SCOPE", f"gradient outside dock title: {component['selector']}")


def check_outputs(root: Path, theme: Path) -> None:
    if not theme.exists():
        warn("THEME_MISSING", f"run scripts/render_qss.py --out {theme}")
    elif re.search(r"\{[A-Za-z0-9_.]+\}", theme.read_text(encoding="utf-8")):
        fail("THEME_UNRESOLVED", "generated QSS contains an unresolved {token}")

    baseline_dir = SKILL_DIR / "baselines"
    baselines = [p for ext in ("*.png", "*.jpg", "*.jpeg") for p in baseline_dir.glob(ext)]
    if not baselines:
        warn("BASELINE_MISSING", "no approved screenshot in skills/pyside6-taste/baselines/")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--style", choices=STYLES, default=DEFAULT_STYLE,
                        help="which bundled style to audit against (default: fluent)")
    parser.add_argument("--tokens", type=Path, default=None,
                        help="override token file (wins over --style)")
    parser.add_argument("--theme", type=Path, default=Path("theme.qss"))
    args = parser.parse_args(argv)

    args.tokens = args.tokens or style_tokens(args.style)

    root = args.root.resolve()
    data = json.loads(args.tokens.read_text(encoding="utf-8"))
    scan_sources(root)
    check_tokens(data)
    check_outputs(root, args.theme if args.theme.is_absolute() else root / args.theme)

    for level, message in issues:
        print(f"{level} {message}")
    n_fail = sum(1 for level, _ in issues if level == "FAIL")
    print(f"AUDIT: {'PASS' if n_fail == 0 else 'FAIL'} ({n_fail} failures)")
    return 1 if n_fail else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
