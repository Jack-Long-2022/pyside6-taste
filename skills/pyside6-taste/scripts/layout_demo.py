"""用模拟读数演示局部筛选、按列比较与选中对象的详情。"""
import argparse
import json
import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPolygonF
from PySide6.QtWidgets import (
    QAbstractItemView, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton, QSplitter,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from qt_capture import capture_widget, init_qt
from render_qss import load_values, render, style_tokens


def configure_table(table, values):
    height = values['geometry.row.height']
    table.verticalHeader().setDefaultSectionSize(height)
    table.verticalHeader().hide()
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setTextElideMode(Qt.ElideRight)
    table.horizontalHeader().setStretchLastSection(False)
    for column in range(table.columnCount()):
        alignment = Qt.AlignLeft if column == 0 else Qt.AlignRight
        table.horizontalHeaderItem(column).setTextAlignment(alignment | Qt.AlignVCenter)


def reading_item(text, values, numeric=False):
    item = QTableWidgetItem(text)
    item.setToolTip(text)
    if numeric:
        font = QFont()
        font.setFamilies([name.strip(" '\"") for name in values['typography.family.mono'].split(',')])
        font.setPixelSize(values['typography.size.ui'])
        item.setFont(font)
        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
    return item


class Trend(QWidget):
    def __init__(self, values):
        super().__init__()
        self.values = values
        self.samples = []
        self.setMinimumHeight(values['geometry.row.height'] * 4)

    def paintEvent(self, event):
        if not self.samples:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(self.values['color.surface']))
        margin = self.values['space.lg']
        area = self.rect().adjusted(margin, margin, -margin, -margin)
        painter.setPen(QColor(self.values['color.grid']))
        for step in range(5):
            level = area.top() + area.height() * step // 4
            painter.drawLine(area.left(), level, area.right(), level)
        points = QPolygonF([
            QPointF(area.left() + area.width() * index / (len(self.samples) - 1),
                    area.bottom() - area.height() * sample / 100)
            for index, sample in enumerate(self.samples)
        ])
        painter.setPen(QColor(self.values['color.accent.metric']))
        painter.drawPolyline(points)


class Demo(QWidget):
    def __init__(self, values, fluent):
        super().__init__()
        self.setObjectName('app')
        self.setWindowTitle('采样记录')
        self.gap = values['space.md']
        self.table = fluent.TableWidget() if fluent else QTableWidget()
        if fluent:
            self.table.setStyleSheet(self.table.styleSheet() + (
                'QTableView::item:selected { '
                f'color: {values["color.text.primary"]}; background-color: {values["color.hover.bg"]}; '
                '}'
            ))
        self.search = fluent.LineEdit() if fluent else QLineEdit()
        self.search.setPlaceholderText('筛选测点名称')
        self.search.setClearButtonEnabled(True)
        self.button = fluent.PushButton if fluent else QPushButton
        self.label = fluent.BodyLabel if fluent else QLabel
        self.count = self.label()
        self.detail_toggle = self.button('收起详情')
        self.trend_toggle = self.button('收起趋势')
        for button in (self.detail_toggle, self.trend_toggle):
            button.setMinimumHeight(values['geometry.button.height.toolbar'])
        toolbar = QHBoxLayout()
        toolbar.setSpacing(self.gap)
        toolbar.addWidget(self.search, 1)
        toolbar.addWidget(self.count)
        toolbar.addWidget(self.detail_toggle)
        toolbar.addWidget(self.trend_toggle)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(['测点', '采样时间（秒）', '读数（%）', '变化量（%）'])
        configure_table(self.table, values)
        self.history = []
        for row in range(48):
            name = f'通道 {row + 1:02d} · {("入口", "出口", "回路")[row % 3]}'
            samples = [50 + 38 * math.sin((index + row) / 7) + 6 * math.sin(index / 2) for index in range(60)]
            self.history.append(samples)
            self.table.insertRow(row)
            data = [name, f'{row * 2.5:.3f}', f'{samples[-1]:.2f}', f'{samples[-1] - samples[-2]:+.2f}']
            for column, text in enumerate(data):
                self.table.setItem(row, column, reading_item(text, values, column > 0))
        self.table.resizeColumnsToContents()
        header = self.table.horizontalHeader()
        header.setMinimumSectionSize(max(self.table.columnWidth(column) for column in range(4)) + self.gap)
        header.setSectionResizeMode(QHeaderView.Stretch)
        self.details = QWidget()
        details = QVBoxLayout(self.details)
        details.setSpacing(self.gap)
        self.title = fluent.SubtitleLabel() if fluent else QLabel()
        if not fluent:
            font = self.title.font()
            font.setWeight(QFont.Weight(values['typography.weight.bold']))
            self.title.setFont(font)
        details.addWidget(self.title)
        self.fields = []
        for label in ('当前读数', '平均值', '最高值', '最低值'):
            line = QHBoxLayout()
            line.addWidget(self.label(label))
            value = self.label()
            value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            line.addWidget(value)
            self.fields.append(value)
            details.addLayout(line)
        details.addStretch()
        self.graph = Trend(values)
        self.caption = self.label()
        self.trend = QWidget()
        chart = QVBoxLayout(self.trend)
        chart.setContentsMargins(0, 0, 0, 0)
        chart.setSpacing(self.gap)
        chart.addWidget(self.caption)
        chart.addWidget(self.graph, 1)
        self.vertical = QSplitter(Qt.Vertical)
        self.vertical.addWidget(self.table)
        self.vertical.addWidget(self.trend)
        self.horizontal = QSplitter(Qt.Horizontal)
        self.horizontal.addWidget(self.vertical)
        self.horizontal.addWidget(self.details)
        for splitter in (self.vertical, self.horizontal):
            splitter.setChildrenCollapsible(False)
            splitter.setStretchFactor(0, 1)
            splitter.setStretchFactor(1, 0)
        layout = QVBoxLayout(self)
        layout.setSpacing(self.gap)
        layout.addLayout(toolbar)
        layout.addWidget(self.horizontal)
        self.search.textChanged.connect(self.filter_rows)
        self.table.currentCellChanged.connect(self.refresh)
        self.detail_toggle.clicked.connect(self.toggle_details)
        self.trend_toggle.clicked.connect(self.toggle_trend)
        self.show_details = True
        self.force_details = False
        self.filter_rows('')
        self.vertical.setSizes([self.table.sizeHint().height(), self.graph.minimumHeight() * 2])
        self.horizontal.setSizes([self.table.sizeHint().width() * 3, self.details.sizeHint().width() * 2])

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_details()

    def update_details(self):
        required = self.table.horizontalHeader().minimumSectionSize() * self.table.columnCount()
        required += self.details.sizeHint().width() + self.gap * 4
        visible = self.show_details and (self.width() >= required or self.force_details)
        self.details.setVisible(visible)
        self.detail_toggle.setText('收起详情' if visible else '展开详情')
        self.detail_toggle.setToolTip('窄窗口可展开详情，表格支持横向滚动' if self.width() < required else '')

    def toggle_details(self):
        self.show_details = self.details.isHidden()
        self.force_details = self.show_details
        self.update_details()

    def toggle_trend(self):
        visible = self.trend.isHidden()
        self.trend.setVisible(visible)
        self.trend_toggle.setText('收起趋势' if visible else '展开趋势')

    def filter_rows(self, query):
        matches = []
        for row in range(self.table.rowCount()):
            visible = query.strip() in self.table.item(row, 0).text()
            self.table.setRowHidden(row, not visible)
            if visible:
                matches.append(row)
        self.count.setText(f'{len(matches)} 条' if matches else '无匹配测点')
        current = self.table.currentRow()
        selected = current if current in matches else (matches[0] if matches else -1)
        self.table.setCurrentCell(selected, 0 if matches else -1)
        self.refresh(selected)

    def refresh(self, row, *unused):
        name = self.table.item(row, 0).text() if row >= 0 else '未选中测点'
        self.title.setText(name)
        samples = self.history[row] if row >= 0 else []
        stats = [samples[-1], sum(samples) / len(samples), max(samples), min(samples)] if samples else []
        for index, field in enumerate(self.fields):
            field.setText(f'{stats[index]:.2f} %' if stats else '—')
        self.caption.setText(f'{name}    最近 60 次采样    0–100 %' if samples else name)
        self.graph.samples = samples
        self.graph.update()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--style', choices=['industrial', 'fluent'], default='fluent')
    parser.add_argument('--capture', action='store_true')
    args = parser.parse_args()
    app = init_qt()
    fluent = None
    if args.style == 'fluent':
        try:
            import qfluentwidgets as fluent
        except ModuleNotFoundError as error:
            if error.name != 'qfluentwidgets':
                raise
            print('缺少 PySide6-Fluent-Widgets，使用工业风。')
            args.style = 'industrial'
        else:
            fluent.setTheme(fluent.Theme.LIGHT)
    path = style_tokens(args.style)
    values = load_values(path)
    app.setStyleSheet(render(json.loads(path.read_text(encoding='utf-8')), values))
    demo = Demo(values, fluent)
    if args.capture:
        print(capture_widget(demo, args.style, size=(1100, 720)))
    else:
        demo.resize(1100, 720)
        demo.show()
        return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
