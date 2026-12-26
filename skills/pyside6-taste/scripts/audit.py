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
# "pyside6-taste" 按相对路径匹配，用于跳过作为子目录随工程分发的技能副本；
# 仓库根目录名本身含 pyside6-taste 时不会误触发（见 scan_sources）。
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "pyside6-taste", "scratch"}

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


def scan_sources(root: Path, theme: Path) -> None:
    # 只按相对路径判断跳过目录：仓库根目录名本身可能含 "pyside6-taste"，
    # 若按绝对 path.parts 判断会把整个业务源码误跳过。
    theme_resolved = theme.resolve()
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in {".py", ".qss"}:
            continue
        rel = path.relative_to(root)
        if (
            any(part in SKIP_DIRS for part in rel.parts)
            or path.name == "theme.qss"
            or path.resolve() == theme_resolved
        ):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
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

    # 分级色与曲线系列色也用于 QLabel 图例/分级文字，因此同样按正文 AA 4.5:1 校验，
    # 且在白底和浅面板底两种主要底色上都要达标。只校验当前方案实际定义了对应 QSS role
    # 的颜色，避免把方案A 新增的正文 role 要求强加到方案B 既有大号统计数字上。
    selectors = " ".join(c["selector"] for c in data.get("components", []))
    text_roles = (
        ("CONTRAST_WARN", "status.warn", 'role="warn"'),
        ("CONTRAST_DANGER", "status.danger", 'role="bad"'),
        ("CONTRAST_INFO", "severity.info", 'role="info"'),
        ("CONTRAST_SERIES_1", "series.1", 'role="series-1"'),
        ("CONTRAST_SERIES_2", "series.2", 'role="series-2"'),
        ("CONTRAST_SERIES_3", "series.3", 'role="series-3"'),
    )
    for code, key, role in text_roles:
        if key not in color or role not in selectors:
            continue
        for bg_key in ("surface", "panel.bg"):
            if bg_key not in color:
                continue
            ratio = contrast(color[key], color[bg_key])
            if ratio < 4.5:
                fail(code, f"{ratio:.2f}:1 below 4.5:1 ({key} on {bg_key})")

    for code, fg_key, bg_key in (
        ("CONTRAST_STATUS_BAR", "text.secondary", "statusbar.bg"),
        ("CONTRAST_FILTER_ACTIVE", "text.primary", "filter.active"),
    ):
        if fg_key in color and bg_key in color:
            ratio = contrast(color[fg_key], color[bg_key])
            if ratio < 4.5:
                fail(code, f"{ratio:.2f}:1 below 4.5:1 ({fg_key} on {bg_key})")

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
        # 刻意只告警：token 与源码检查可独立运行；完整流程应先 render_qss 再传入 --theme。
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
    theme = args.theme if args.theme.is_absolute() else root / args.theme
    data = json.loads(args.tokens.read_text(encoding="utf-8"))
    scan_sources(root, theme)
    check_tokens(data)
    check_outputs(root, theme)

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
