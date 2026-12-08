# DESIGN.md — PySide6 界面的可执行设计规范

唯一真值来源：`tokens/<style>.json`（方案A 工业风 = `industrial.json`，方案B Fluent 现代风 = `fluent.json`）。这份文档解释「怎么用」，不重复数值；数值改动只改 JSON，然后重新生成 `theme.qss`。

**2026-12-08 双方案并存（用户确认）**：两套基准同时有效，用户可二选一：
- **方案A 工业风**（`--style industrial`）：纯 PySide6 原生控件 + QSS，零第三方依赖。来自最初的三张 CANoe 截图（`references/screenshots/`）。目标机器没装 `qfluentwidgets` 时**默认走这套**。
- **方案B Fluent 现代风**（`--style fluent`，默认）：QFluentWidgets 控件负责形态，token + QSS 负责语义色。需 `pip install PySide6-Fluent-Widgets`。
- 两套共享：`RULES.md` 全部硬规则、「终端不用纯黑」、token→QSS 管线、闸门 A/B 流程、审计与截图验收。差别只在控件形态与圆角/阴影尺度。

## 1. 三条硬约束（两套方案通用）

1. **形态来源按方案区分**：Fluent 方案控件形态由 QFluentWidgets 提供（映射见第 3 节），QSS 只管语义色；工业风方案控件形态**全部由 `theme.qss` 绘制**（直角卡片、1px 边框、原生按钮/表格/输入框），不允许引入第三方控件。
2. **语义色由 `theme.qss` 提供**，用 `setProperty("role", ...)` 表达——这是两套方案共用的同一套 role：
   - 状态：`label.setProperty("role", "ok" | "bad" | "idle")`（绿 / 红 / 灰）
   - 统计数字：`number.setProperty("role", "number" | "number-success" | "number-warn" | "big")`
   - 次要文字：`label.setProperty("role", "secondary" | "hint" | "link")`
   - 终端输出：`plain_text_edit.setProperty("role", "terminal")`
   （工业风下所有控件都是原生的，role 对全部控件生效；Fluent 下只有原生 QLabel / QPlainTextEdit 生效，Fluent 控件自带样式会覆盖 QSS。）
3. **写完必须看图**：离屏截图 → 对照第 5 节清单 → 不过就改。代码看着对不算交付。

## 2. 技术契约

### 2a. Fluent 方案特有（踩坑点）

- 安装：`pip install PySide6-Fluent-Widgets`（包名 `qfluentwidgets`）。**不要和 PyQt 版混装**，四个包共用 `qfluentwidgets` 包名，混装会崩。
- 顺序：`app = QApplication(...)` → `setTheme(Theme.LIGHT)` → `app.setStyleSheet(theme.qss)` → 建窗口。反了会导致 Fluent 样式被 QSS 覆盖。
- 版本：官方警告 PySide6 6.10+ 可能有样式问题、建议降到 6.7.2。2026-12-07 在 **6.12.1 实测正常**，警告未触发；如在其他机器出现样式异常，按官方建议降版本。
- 许可：GPLv3。个人 / 内部使用免费；对外分发或商用需买 QFluentWidgets Pro 授权，或改用 MIT 的 `FluentQt`。
- `TableWidget()` 构造**不接受**行列数，必须 `TableWidget(); widget.setColumnCount(n); widget.setRowCount(n)`（原生 `QTableWidget(0, n)` 会 TypeError）。

### 2b. 工业风方案特有（踩坑点）

- 生成命令：`python render_qss.py --style industrial --out theme.qss`；审计：`python audit.py --style industrial --root .`。
- 控件全用原生 `QPushButton` / `QLineEdit` / `QTableWidget` / `QTabWidget` / `QToolButton`，样式全部来自 `theme.qss`（48 条规则已覆盖）。**不许引入 qfluentwidgets**——两套依赖混装等于样式分叉。
- 直角是基准：卡片/输入框 `radius.none=0`，按钮最多 `radius.sm=4`；出现圆角大于 4px 即违规（audit 会拦）。
- 渐变只允许出现在 `QDockWidget::title`（标题栏蓝渐变是 CANoe 唯一保留的渐变）。
- 密度优先：行高 28px、工具栏按钮 32px，不追求 Fluent 的大控件高度。
- 语义 role 与 Fluent 方案完全同名同义（`ok/bad/idle/number/secondary/terminal/section/...`），模板 `templates/ui/` 的 `Collapsible` / `LogPanel` 两套方案直接通用。

## 3. 控件映射（原生 → Fluent，仅方案B）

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

## 4. 布局规则（两套通用，控件名按方案替换）

- 主区：Fluent 用 `Pivot` 顶部导航 + `QStackedWidget` 切页；工业风用原生 `QTabWidget`。页内正文都用 `QVBoxLayout` / `QHBoxLayout` / `QSplitter`。
- 间距只用 `space` token：2 / 4 / 8 / 12 / 16 / 24。卡片内边距 12~16，分组之间 12。
- 行高 / 控件高度用 `geometry` token（Fluent 默认比原生高，这是现代感的来源；工业风走 28/32px 密度基准）。
- 基准字号 `typography.size.ui` / `size.md` = 12px；Fluent 下标题层级交给 `TitleLabel` / `SubtitleLabel` / `BodyLabel`，不手写字号；工业风下标题用 `role=section` / 加粗，同样不手写字号。
- 区域折叠、屏幕适配、局部滚动和任务空间分配遵守 `RULES.md` 第 1/4/5/6 条。纵向区块复用 `Collapsible(title)`；标题条带 `role=section`；外层布局决定伸展策略，短表单按内容占高，观察区获得剩余空间。
- 页面结构使用固定操作条 + 可伸展内容视口；将操作条放在 `QScrollArea` 外。表格、终端等已有滚动能力的控件直接放入布局或 `QSplitter`。长表单可用 `QScrollArea.setWidgetResizable(True)`，并检查子控件 minimumSize/sizeHint，确保它不会将外层窗口撑出屏幕。
- 持续操作页面向外层壳声明自行管理滚动，壳层按该契约直接承载页面；检查整条布局链的尺寸约束，按 `RULES.md` 第 5 条验收，而非只关闭滚动条。
- 按 `RULES.md` 第 7 条区分主任务与辅助区：辅助组使用就地折叠标题与状态摘要，空辅助组按内容占高；`QSplitter` 的伸展权重与最小尺寸保护主观察区，聚焦模式保存并恢复原布局。
- 显隐与分隔状态分开记录用户选择和临时适配结果，resize 只计算当前可容纳的布局，不覆盖用户偏好；默认值与恢复优先级遵守 `RULES.md` 第 1 条。
- 操作条按 `RULES.md` 第 8 条绑定同一份选择与目标上下文，标签切换、目标切换和连接变化时同步刷新按钮、标题与摘要；载入和执行使用独立动作。
- 按 `RULES.md` 第 6/10 条先确定参与判断的指标与对象，再安排紧凑总览和可伸展详情；宽窗口重排关联区域，观察、分析和排障时分别分配空间。
- 状态展示按 `RULES.md` 第 9 条区分输入、请求、确认与观测，并关联对象、来源和更新时间；摘要保留独立状态维度，未知、过期和受限状态带核实或恢复入口。
- 按 `RULES.md` 第 8/10 条分别绑定观察范围与操作范围；数据动作标明作用范围，动态图形明确系列与尺度，检查历史细节时保留稳定视图与返回实时状态的入口。
- 按 `RULES.md` 第 11 条先梳理任务依赖和完成条件再分组；编辑上下文维护来源、未保存状态及保存反馈，验证结果关联对应输入版本，切换或重载覆盖未保存工作前提供处理路径。
- 按 `RULES.md` 第 8/9/12 条分别绑定焦点、批量选择与业务属性；标签和结果栏目使用准确语义，只读信息与可编辑输入可辨，输入控件就近呈现单位、格式、范围与校验反馈。
- 日志区：一律用 `LogPanel()`，自带清空 / 复制 / 保存 / 转Agent分析四按钮。

## 5. 交付前逐条看（看图，不是看代码）

**通用（两套都要过）：**
- [ ] 状态是否区分绿（完成）、红（失败）、灰（等待/暂停/未知）？
- [ ] 每个日志区是否都有清空 / 复制 / 保存 / 转Agent分析四个按钮？
- [ ] 每个独立业务区域都有折叠和恢复入口？收起后空间归还给观察区，展开后内容和布局状态恢复？
- [ ] 短表单、按钮和标题按内容占高？主要观察区获得足够空间？剩余空白与无数据状态能区分？
- [ ] 固定操作区、视口边界、屏幕适配已完成第 5a 节验收？
- [ ] 首次进入突出主任务，辅助区可就地发现和展开，收起后仍能确认生效设置，空辅助区不占预留高度？
- [ ] 当前选择、动作与作用目标可在操作区确认，按钮和双击行为一致，载入与执行可区分？
- [ ] 终端 / 日志输出区是否是白底细框，没有变回纯黑块？
- [ ] 中文文字是否清晰（字体族含 Microsoft YaHei UI，最小 10px）？
- [ ] 业务代码里有没有硬编码色值 / 字号 / 间距？

**Fluent 方案专属：**
- [ ] 主按钮是否是 `PrimaryPushButton` 且带图标？次要按钮是否 `PushButton` 带图标？
- [ ] 表格 / 列表是否是 Fluent 控件（圆角、斑马纹、hover 高亮）？
- [ ] 统计卡片是否是 `SimpleCardWidget`，数字按语义蓝 / 橙 / 绿？
- [ ] 顶部导航是否是 `Pivot`（不是原生 QTabWidget 的灰方块）？
- [ ] 有没有 Fluent 控件被 QSS 强行改成直角灰底（说明加载顺序错了）？

**工业风方案专属：**
- [ ] 卡片是否白底 + 1px 边框直角（没有灰色圆角砖）？
- [ ] 工具栏按钮/表格是否是原生控件 + QSS 样式（没有混入 Fluent 控件）？
- [ ] 蓝色是否只出现在强调处（选中、主按钮、指标数字、dock 标题渐变），没有大面积色块？
- [ ] 表格是否有清晰网格线（`gridline-color`），信息密度是否够？

### 5a. 布局与交互验收

以下为验收场景，不是 UI 像素 token。每次记录物理分辨率、系统缩放、Qt 实际可用逻辑区域、窗口尺寸、页面及结果。产品有更小的目标屏幕时追加测试；不能只凭分辨率推算窗口可用高度。

| 物理分辨率 | Windows 缩放 | 重点 |
|---|---|---|
| 1366 × 768 | 100% | 小屏首屏操作与最小窗口 |
| 1920 × 1080 | 100%、125%、150% | 常用桌面与高缩放降级 |
| 2560 × 1440 | 125%、150% | 常用高分屏与空间分配 |
| 3840 × 2160 | 150%、200% | 高 DPI 清晰度与逻辑尺寸 |

- 每个页面及对话框检查默认、最大化、还原、拖小窗口；窗口外框、关键按钮、状态和恢复入口均在可用屏幕内，无重叠与截断。
- 每个内容视口分别滚到上下和左右极端，确认固定操作仍可见，两条滚动条仍可达；长数据、长标签和空数据都要覆盖。
- 逐个折叠区域，再全部折叠并恢复；确认宽高回收、输入/选择/滚动位置保留；切页和重启后按规则恢复。重启后屏幕变小也能操作。
- 在日志持续追加、任务运行时调整窗口和分栏，检查停止、发送及保存操作可达；观察视口不被辅助区域挤没。
- 对持续操作工作区，在各尺寸下选择列表首项和末项并滚动局部内容：主操作与目标状态始终可见，无整页纵向滚动，也无通过隐藏滚动条造成的内容裁切。
- 检查首次进入、辅助信息为空及设置生效后收起的状态；展开/收起辅助区时主观察区获得相应空间，一键聚焦后可恢复输入、选择和布局。
- 手动隐藏面板、修改分隔比例，再往返跨越响应式阈值并切页/重启；显隐偏好不被覆盖，比例在当前可用范围内恢复，临时适配不写成用户偏好。
- 切换对象类型、作用目标和连接状态，核对当前选择、动作标签、目标摘要及实际调用上下文一致；分别验证载入、执行和双击行为。
- 在宽窄窗口检查同屏比较所需指标、操作与反馈；数据为空、填充后及任务切换时，关键结果不被导航或空组件挤出，超量对象能筛选或分组比较。
- 分别改变输入、提交请求、返回确认与观测值，模拟延迟、暂停、失败和对象切换；核对已生效事实、更新时间、旧值标记及受限操作，关联读数变化不冒充其他状态确认。
- 独立改变观察和操作对象，核对两者表达及实际动作范围；检查数据动作的对象/范围、不同后果动作的区分，以及阻塞时能否找到可行下一步。
- 动态数据持续到达时检查指定范围与短暂变化，核对系列、单位、时间和尺度含义；检查视图稳定性、跟随状态与返回实时视图的行为。
- 沿主要任务完成一次定位、编辑、验证与保存（仅覆盖产品支持的阶段），核对分组、主要动作和完成反馈；覆盖未保存时切换/重载/离开、保存失败及修改后旧结果的适用性。
- 分别改变焦点、批量集合与业务属性，核对动作实际范围及数量；检查动作完成后的持续状态、结果栏目语义，以及只读/禁用能力、输入约束和错误能否就地理解。
- 测试外接屏断开、跨屏移动与缩放改变，保存布局失效时能自动约束并恢复默认布局。
- 截图记录视觉结果，实际操作记录滚动、折叠和恢复结果。未运行目标应用的项目标记“待验证”。

## 6. 禁用清单（每次纠正都往这里加）

**通用：**
- 纯黑背景（含终端 / 日志输出区）。
- 硬编码色值、字号、间距。
- 业务代码里手写样式绕过 token 管线。

**Fluent 方案：**
- 原生 `QPushButton` / `QTableWidget` / `QLineEdit` / `QTabWidget` 直接出现在界面里（除了必须保持原生的 `QPlainTextEdit` 日志区）。
- 在 QSS 里手写 Fluent 控件的样式规则（会被控件自身覆盖，且造成维护分叉）。
- `setTheme()` 放在 `setStyleSheet()` 之后（顺序反了）。
- emoji 当图标（用 `FluentIcon`）。
- 混装 PyQt / PySide 各版本的 Fluent 包。

**工业风方案：**
- 引入 `qfluentwidgets` 或任何第三方控件包（本方案的价值就是零依赖）。
- 圆角超过 4px、卡片用灰色圆角砖（基准是白底 + 1px 边框直角）。
- QSS 里新增除 dock 标题以外的渐变。
- 蓝色大面积铺底（蓝色只做强调色）。
