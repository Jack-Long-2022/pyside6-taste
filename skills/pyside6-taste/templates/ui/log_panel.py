"""日志面板：只读输出 + 四个固定操作按钮。所有日志显示区共用这一份。"""
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QPlainTextEdit,
                               QPushButton, QVBoxLayout, QWidget)


class LogPanel(QWidget):
    analysis_requested = Signal(str)

    def __init__(self, placeholder=""):
        super().__init__()
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setProperty("role", "terminal")
        if placeholder:
            self.output.setPlaceholderText(placeholder)

        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        box.addWidget(self.output, 1)

        row = QHBoxLayout()
        for text, fn in (("清空日志", self.clear_log),
                         ("复制日志", self.copy_log),
                         ("保存日志", self.save_log),
                         ("转Agent分析", self.to_agent)):
            button = QPushButton(text)
            button.clicked.connect(fn)
            row.addWidget(button)
        row.addStretch()
        box.addLayout(row)

    def text(self):
        return self.output.toPlainText()

    def set_text(self, text):
        self.output.setPlainText(text)

    def append(self, text):
        self.output.moveCursor(QTextCursor.End)
        self.output.insertPlainText(text if text.endswith("\n") else text + "\n")
        self.output.ensureCursorVisible()

    def clear_log(self):
        self.output.clear()

    def copy_log(self):
        QApplication.clipboard().setText(self.text())

    def save_log(self):
        path, _ = QFileDialog.getSaveFileName(self, "保存日志", "log.txt", "文本文件 (*.txt)")
        if path:
            Path(path).write_text(self.text(), encoding="utf-8")

    def to_agent(self):
        text = self.text()
        if not text.strip():
            return
        QApplication.clipboard().setText(text)
        self.analysis_requested.emit(text)
