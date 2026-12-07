# GUI 硬规则（固定位置，每次生成 / 评审前必读）

来源：用户 2026-12-07 明确要求。这三条适用于所有 PySide6 界面，不是某个页面的特例。

**2026-12-08 双方案并存**：界面基准有两套——方案A 工业风（`tokens/industrial.json`，纯原生控件，零依赖）、方案B Fluent 现代风（`tokens/fluent.json`，默认；需 `qfluentwidgets`，没装自动降级方案A）。用户确认方案后，下面的三条硬规则**在两套方案里同等生效**，实现差异只有一点：方案B 下状态徽章保持原生 `QLabel` 挂 role（Fluent 的 `BodyLabel` 会覆盖 QSS 语义色）；方案A 下全部控件都是原生的，role 直接生效。

## 1. 区块必须可折叠

- 一个页签里纵向堆两个以上大区块时，每块都要有可点击的标题条（▾ / ▸）。
- 展开的区块 `stretch=1` 吃满剩余空间，收起的只留约 24px 标题条。
- 统一用 `Collapsible`，不要每个页面各写一套。目标工程若还没有这个组件，从本技能的 `templates/ui/collapsible.py` 复制到工程的 `assistant/ui/` 下。

## 2. 凡是日志显示，都要配四个按钮

固定四个：**清空日志 / 复制日志 / 保存日志 / 转 Agent 分析**。

- 统一用 `LogPanel`，不要复制粘贴按钮代码。目标工程若还没有，从本技能的 `templates/ui/log_panel.py` 复制到工程的 `assistant/ui/` 下。
- 「清空」只清文本；「复制」进剪贴板；「保存」落 txt 文件。
- 「转 Agent 分析」：把日志复制进剪贴板，并发 `analysis_requested` 信号；由所在页面决定怎么接——命令台页把 `agent-autoloop ask --text ` 填进输入框并把光标留在末尾（不自动执行），其他页切到命令台再做同样动作。
- 判断标准：只要是只读的、持续追加的文本输出区（终端、操作记录、时间线、事实流），都算日志。

## 3. 凡是状态类，都要有红 / 绿 / 灰三态

- **绿** `role=ok`：完成、正常、通过。
- **红** `role=bad`：失败、异常、缺失。
- **灰** `role=idle`：等待、未运行、暂停、未知。
- 颜色只能从 token 取，用 `setProperty("role", ...)` 表达；不许在业务代码里写色值。
- 状态出现在表格列里时，用带 role 的 `QLabel` 通过 `setCellWidget` 放入单元格，而不是给 `QTableWidgetItem` 硬设前景色。

---

## 回写约定

用户以后每加一条规则，直接追加到本文件对应编号下；若涉及数值或新 role，同步改当前方案的 `tokens/<style>.json`（fluent / industrial）、`references/DESIGN.md`，并在项目 `docs/gui-taste/state.md` 记一笔。
