#!/usr/bin/env python3
"""Capture PySide6 widgets offscreen so an agent can look at the render.

Adapted from talmolab/sleap .claude/skills/qt-testing with deterministic sizing
and baseline comparison added.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable

DEFAULT_OUT = Path("scratch/.qt-screenshots")


def _qt():
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        raise RuntimeError(
            "PySide6 is not installed in this interpreter. "
            "Use: uv run --with PySide6 python scripts/qt_capture.py"
        ) from exc
    return Qt, QApplication


def init_qt():
    """Create the QApplication once; force reproducible rendering settings."""
    _, QApplication = _qt()
    # Windows 的 offscreen 平台缺中文字体，会把中文渲染成方框。
    # 原生平台 + WA_DontShowOnScreen 才能既不出窗口、又和真实渲染一致。
    if os.name != "nt":
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if os.environ.get("QT_SCALE_FACTOR") not in (None, "1"):
        print("WARNING: QT_SCALE_FACTOR != 1; screenshots may not match baselines.", file=sys.stderr)
    app = QApplication.instance()
    return app if app is not None else QApplication(sys.argv)


def _settle() -> None:
    _, QApplication = _qt()
    app = QApplication.instance()
    if app is not None:
        app.processEvents()
        app.processEvents()


def capture_widget(
    widget,
    description: str,
    output_dir: Path | str = DEFAULT_OUT,
    *,
    size: tuple[int, int] | None = None,
) -> Path:
    """Render a widget without popping a window, save PNG, return the path."""
    Qt, _ = _qt()
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    if size is not None:
        widget.resize(*size)
    widget.setAttribute(Qt.WA_DontShowOnScreen, True)
    widget.show()
    _settle()

    pixmap = widget.grab()
    if pixmap.isNull():
        raise RuntimeError(f"grab() returned a null pixmap for {description!r}")

    name = f"{datetime.now():%Y-%m-%d.%H-%M-%S}_{description.replace(' ', '_').replace('/', '-')}.png"
    path = out / name
    if not pixmap.save(str(path)):
        raise RuntimeError(f"failed to save {path}")
    widget.hide()
    return path


def capture_states(
    widget,
    states: dict[str, Callable[[], None]],
    output_dir: Path | str = DEFAULT_OUT,
    *,
    size: tuple[int, int] | None = None,
) -> dict[str, Path]:
    """Capture the same widget in several states (e.g. default / hover / error)."""
    captured: dict[str, Path] = {}
    for label, action in states.items():
        action()
        _settle()
        captured[label] = capture_widget(widget, label, output_dir, size=size)
    return captured


def compare_to_baseline(current: Path, baseline: Path, diff_out: Path | None = None) -> float:
    """Return the ratio of changed pixels. Requires Pillow."""
    try:
        from PIL import Image, ImageChops
    except ImportError as exc:
        raise RuntimeError("Pillow is required: uv run --with Pillow python ...") from exc

    with Image.open(current) as a, Image.open(baseline) as b:
        a = a.convert("RGB")
        b = b.convert("RGB")
        if a.size != b.size:
            raise ValueError(f"size mismatch: current={a.size}, baseline={b.size}")
        diff = ImageChops.difference(a, b).convert("L")
        changed = sum(1 for value in diff.getdata() if value > 8)
        if diff_out is not None:
            diff_out.parent.mkdir(parents=True, exist_ok=True)
            diff.save(diff_out)
    return changed / (a.size[0] * a.size[1])


def _self_test() -> int:
    from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

    init_qt()
    widget = QWidget()
    widget.setWindowTitle("pyside6-taste capture test")
    layout = QVBoxLayout(widget)
    layout.addWidget(QLabel("Industrial GUI capture test"))
    row = QHBoxLayout()
    row.addWidget(QPushButton("OK"))
    row.addWidget(QPushButton("Cancel"))
    layout.addLayout(row)
    path = capture_widget(widget, "self_test", size=(420, 160))
    print(f"Captured: {path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(_self_test())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
