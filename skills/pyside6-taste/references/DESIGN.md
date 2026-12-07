# DESIGN.md — PySide6 界面的可执行设计规范

唯一真值来源：`tokens/theme.json`。这份文档解释「怎么用」，不重复数值；数值改动只改 JSON，然后重新生成 `theme.qss`。

**2026-12-07 方向变更（用户确认）**：从 CANoe 工业基准整体转向 **Fluent 现代风**。旧基准里的「直角 / 禁渐变 / 禁圆角 / 密度优先 / 灰色面板 / 蓝色只做状态色」条款已作废，保留的只有三条硬规则（折叠 / 日志四按钮 / 状态三色）和「终端不用纯黑」。

## 1. 三条硬约束

1. **控件形态由 QFluentWidgets 提供，不在 QSS 里重画**。按钮、输入框、表格、列表、标签栏、卡片一律用 Fluent 控件类（映射见第 3 节），自带的圆角、阴影、hover、动效直接生效。
2. **语义色仍由 `theme.qss` 提供**，用 `setProperty("role", ...)` 表达。Fluent 控件自带样式会覆盖通用 QSS，所以语义色只挂在**原生 QLabel / QPlainTextEdit** 上（它们没有 Fluent 皮肤）：
   - 状态：`label.setProperty("role", "ok" | "bad" | "idle")`（绿 / 红 / 灰）
   - 统计数字：`number.setProperty("role", "number" | "number-success" | "number-warn" | "big")`
   - 次要文字：`label.setProperty("role", "secondary" | "hint" | "link")`
   - 终端输出：`plain_text_edit.setProperty("role", "terminal")`
3. **写完必须看图**：离屏截图 → 对照第 5 节清单 → 不过就改。代码看着对不算交付。

## 2. 技术契约（Fluent 特有，踩坑点）

- 安装：`pip install PySide6-Fluent-Widgets`（包名 `qfluentwidgets`）。**不要和 PyQt 版混装**，四个包共用 `qfluentwidgets` 包名，混装会崩。
- 顺序：`app = QApplication(...)` → `setTheme(Theme.LIGHT)` → `app.setStyleSheet(theme.qss)` → 建窗口。反了会导致 Fluent 样式被 QSS 覆盖。
- 版本：官方警告 PySide6 6.10+ 可能有样式问题、建议降到 6.7.2。2026-12-07 在 **6.12.1 实测正常**，警告未触发；如在其他机器出现样式异常，按官方建议降版本。
- 许可：GPLv3。个人 / 内部使用免费；对外分发或商用需买 QFluentWidgets Pro 授权，或改用 MIT 的 `FluentQt`。
- `TableWidget()` 构造**不接受**行列数，必须 `TableWidget(); widget.setColumnCount(n); widget.setRowCount(n)`（原生 `QTableWidget(0, n)` 会 TypeError）。

## 3. 控件映射（原生 → Fluent）

| 原生 | Fluent 控件 | 备注 |
|---|---|---|
| `QPushButton` 次要 | `PushButton(text, icon=...)` | 图标用 `FluentIcon.XXX`；大部分场景都带图标 |
| `QPushButton` 主操作 | `PrimaryPushButton(text, icon=...)` | 一个页面尽量只有一个主按钮 |
| `QLineEdit` | `LineEdit()` | 搜索场景用 `SearchLineEdit()` |
| `QTableWidget` | `TableWidget()` | 斑马纹 / hover / 圆角由控件自带；构造见第 2 节 |
| `QListWidget` | `ListWidget()` | 同上 |
| `QLabel` 标题 | `TitleLabel()` / `SubtitleLabel()` | 层级靠控件类型，不靠手写字号 |
| `QLabel` 正文 | `BodyLabel()` / `CaptionLabel()` | 带 `role` 的状态文字**保持原生 QLabel**，否则 QSS 语义色失效 |
| `QFrame` 统计卡片 | `SimpleCardWidget()` | 圆角 + 阴影自带；数字标签保持原生 `QLabel` 挂 role |
| `QTabWidget` | `Pivot()` + `QStackedWidget` | `addItem(routeKey, text)` / `setCurrentItem(key)` / `currentItemChanged.connect(...)` |
| `QPlainTextEdit` 日志 | **保持原生** | 挂 `role=terminal`，QSS 给白底细框 + 等宽字体；Fluent 无对应控件 |

## 4. 布局规则

- 主区：`Pivot` 顶部导航 + `QStackedWidget` 切页；页内正文用 `QVBoxLayout` / `QHBoxLayout` / `QSplitter`。
- 间距只用 `space` token：2 / 4 / 8 / 12 / 16 / 24。卡片内边距 12~16，分组之间 12。
- 行高 / 控件高度用 `geometry` token（Fluent 默认比原生高，这是现代感的来源，不再追求 20px 极限密度）。
- 基准字号 `typography.size.ui` / `size.md` = 12px；标题层级交给 `TitleLabel` / `SubtitleLabel` / `BodyLabel`，不手写字号。
- 多区块页签：用 `Collapsible(title)`，标题条带 `role=section`；展开区 stretch=1，收起只留标题条。
- 日志区：一律用 `LogPanel()`，自带清空 / 复制 / 保存 / 转Agent分析四按钮。

## 5. 交付前逐条看（看图，不是看代码）

- [ ] 主按钮是否是 `PrimaryPushButton` 且带图标？次要按钮是否 `PushButton` 带图标？
- [ ] 表格 / 列表是否是 Fluent 控件（圆角、斑马纹、hover 高亮）？
- [ ] 统计卡片是否是 `SimpleCardWidget`，数字按语义蓝 / 橙 / 绿？
- [ ] 顶部导航是否是 `Pivot`（不是原生 QTabWidget 的灰方块）？
- [ ] 状态是否区分绿（完成）、红（失败）、灰（等待/暂停/未知）？
- [ ] 每个日志区是否都有清空 / 复制 / 保存 / 转Agent分析四个按钮？
- [ ] 多区块页签是否有折叠标题条？展开的那块是否吃满剩余空间？
- [ ] 终端 / 日志输出区是否是白底细框，没有变回纯黑块？
- [ ] 中文文字是否清晰（字体族含 Microsoft YaHei UI，最小 10px）？
- [ ] 有没有 Fluent 控件被 QSS 强行改成直角灰底（说明加载顺序错了）？
- [ ] 业务代码里有没有硬编码色值 / 字号 / 间距？

## 6. 禁用清单（每次纠正都往这里加）

- 原生 `QPushButton` / `QTableWidget` / `QLineEdit` / `QTabWidget` 直接出现在界面里（除了必须保持原生的 `QPlainTextEdit` 日志区）。
- 在 QSS 里手写 Fluent 控件的样式规则（会被控件自身覆盖，且造成维护分叉）。
- `setTheme()` 放在 `setStyleSheet()` 之后（顺序反了）。
- emoji 当图标（用 `FluentIcon`）；纯黑背景（含终端 / 日志输出区）。
- 硬编码色值、字号、间距。
- 混装 PyQt / PySide 各版本的 Fluent 包。
