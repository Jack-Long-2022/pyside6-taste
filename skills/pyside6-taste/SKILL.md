---
name: pyside6-taste
description: 当用户要生成、改造或评审 PySide6/Qt Widgets 桌面 GUI 的界面样式时触发。双方案基准：方案B Fluent 现代风（默认，需 qfluentwidgets），方案A CANoe 工程工业风（零依赖，没装 Fluent 包时自动降级）。先确认风格 brief，再从 token 生成 QSS，离屏截图逐项验收，人工纠正回写规范。
---

# PySide6 Taste

把审美变成可复用的工程约束。两套基准并存，用户选一个：
- **方案A 工业风**（`tokens/industrial.json`）：纯 PySide6 原生控件 + QSS，零第三方依赖。视觉基准来自 `references/screenshots/` 三张 CANoe 界面截图，交互基准来自 CANoe 19 Dashboard 布局、窗口同步、数据流与分层过滤等实证调研（见 `docs/gui-taste/canoe-ui-research.md` 与 `DESIGN.md` 第 7 节）；核心是工程可验证性，不是单纯的灰白直角。
- **方案B Fluent 现代风**（`tokens/fluent.json`，默认）：QFluentWidgets 控件 + token 语义色，需 `pip install PySide6-Fluent-Widgets`。

## 开始前必读

0. `references/RULES.md` — 通用硬规则第 1–20 条（布局与可达性 / 日志操作 / 状态三态与分级 / 操作与目标确认 / 比较与证据检查 / 任务与编辑闭环 / 控件与输入契约 / 运行阶段与配置锁 / 处理链 / 多视图同步 / 分层过滤 / 全局显示契约 / 异常直达 / 窗口聚焦与布局预设），最高优先级，两套方案通用
1. `references/TASTE.md` — 设计决定及其理由（Trigger/Decision/Reason/Evidence/Trade-off），含方案A 专属 A1–A9
2. `references/DESIGN.md` — 组件规格、布局规则、禁用清单（按方案区分）；方案A 另按第 7 节落实 CANoe 式组件与交互规格。按 `TASTE.md` 第 16 条结合当前任务判断视觉主次、分组和字体层级。密集数据页面可运行 `scripts/layout_demo.py` 对照两套浅色主题。
3. `tokens/fluent.json` 或 `tokens/industrial.json` — 唯一色值/字号/间距来源（按选定方案）

不要凭记忆做界面。每次都读这三个文件。

## 闸门 A：先锁方案和风格，再写代码

仅更新规则或评审截图时，直接沿用已有方案开展工作，无需重新选择风格；不运行目标 GUI 就不能声称完成交互或屏幕适配验收。生成或改造 GUI 时执行以下步骤。

**第一步：定方案。** 问用户二选一（一句话说清差别就行）：
- 方案A 工业风：直角、密度优先、零第三方依赖，Windows 工程软件质感
- 方案B Fluent 现代风（默认推荐）：圆角、图标、动效，需要装 `PySide6-Fluent-Widgets`

**自动降级检测**：用户选了方案B，先用目标解释器探测 `python -c "import qfluentwidgets"`。导入失败就明确告知：「这台机器没装 PySide6-Fluent-Widgets，本次先按方案A 工业风做；要 Fluent 效果请运行 `pip install PySide6-Fluent-Widgets` 后重跑」。**不许在没装包的机器上硬写 Fluent 控件**，也不许装包前不告知直接换方案。

**第二步：输出一份简短的风格 brief** 给用户确认：
- 用哪一层级结构（Ribbon / 左树 + 主表 / 对话框；Fluent 方案是 Pivot 顶部导航）
- 用哪些语义标记（primary / file / secondary / divider；方案A 另可用 warn / info / series-* / mode / flow-switch / filter / marker-bar）
- 若界面涉及运行阶段、处理链或多视图观察，按 `RULES.md` 第 14–20 条说明哪些契约生效（模式与配置锁、通断链路、同步参考点、分层过滤、全局显示契约、异常直达、临时聚焦与布局预设）；选方案A 时再按 `DESIGN.md` 第 7 节落实具体控件与手势
- 明确说明将禁用清单里的哪些项

**用户确认前不许写 UI 代码。** 确认后把方案选择和 brief 记入项目 `docs/gui-taste/state.md`，中断后续跑从这里恢复。若该文件的「风格 brief」已存在且标为已确认，直接复用，不再重复询问。

## 实现

1. 先定位本技能目录（下称 `<skill-dir>`）：就是**本 `SKILL.md` 所在的那个文件夹的绝对路径**。下文所有 `<skill-dir>` 都要替换成这个真实路径再执行，不要原样照抄，也不要写死任何工具专属目录（不同工具的安装位置不一样）。

2. 在项目根目录生成样式（用能 `import PySide6` 的那个 Python；Windows 上不一定是PATH里的 `python`）。`--style` 必须与闸门 A 锁定的方案一致：
   ```bash
   python "<skill-dir>/scripts/render_qss.py" --style fluent --out theme.qss    # 方案B Fluent（默认）
   python "<skill-dir>/scripts/render_qss.py" --style industrial --out theme.qss  # 方案A 工业风
   ```
3. 程序启动时加载：`app.setStyleSheet(Path("theme.qss").read_text(encoding="utf-8"))`。**方案B 还必须在它之前调 `setTheme(Theme.LIGHT)`**（见 `DESIGN.md` 第 2a 节）。
4. 主窗口 `setObjectName("app")`；特殊状态用 `setProperty("role", ...)`，见 `DESIGN.md` 第 1 节。两套方案共用同一套 role。
5. 布局用 `QVBoxLayout` / `QHBoxLayout` / `QSplitter`，间距只取 `space` token（2/4/8/12/16/24）。方案A 控件全用原生类；方案B 控件映射见 `DESIGN.md` 第 3 节。
6. 禁止在业务代码里出现色值、字号、间距字面量。`QSS` 里也不许手写数值——改对应方案的 `tokens/<style>.json` 再生成。

## 闸门 B：看图验收

按顺序跑，不过就改，最多 3 轮；3 轮仍不过就停下来报告，不要硬交付。

```bash
python "<skill-dir>/scripts/render_qss.py" --style <industrial / fluent> --out theme.qss
python "<skill-dir>/scripts/audit.py" --style <方案A 用 industrial / 方案B 用 fluent> --root . --theme theme.qss
uv run --with PySide6 python "<skill-dir>/scripts/qt_capture.py"
```

- `audit.py`：确定性检查（硬编码色值/字号、对比度、行高、圆角上限按方案区分、渐变范围、theme 是否过期）。
- `qt_capture.py`：截图到 `scratch/.qt-screenshots/`。在业务脚本里调用 `capture_widget(window, "main", size=(1280, 800))` 抓主窗口，再用 `capture_states()` 抓关键状态。
  **Windows 坑**：不要用 `QT_QPA_PLATFORM=offscreen`，它缺中文字体，会把中文渲染成方框。用原生平台 + `Qt.WA_DontShowOnScreen`，既不弹窗又能正确渲染中文（已在 2026-12-07 实测确认）。
- 然后**读截图**，逐条对照 `DESIGN.md` 第 5 节清单。有 baseline 时用 `compare_to_baseline()` 算变化像素比例。
- 按 `DESIGN.md` 第 5a 节测试屏幕与缩放组合、滚动两端、区域折叠恢复、窗口缩放和运行状态；静态截图与 `audit.py` 不能替代交互验收。

## 纠正回写（这是「一次固化」的关键）

用户每指出一处不对、或明确接受一项待确认决策，都按同一流程落盘——**接受和纠正同等对待，不落盘等于没固化**：
1. 判断是新原则还是已有原则被违反。
2. 新原则 → 用户明确要求的全局硬规则写进 `references/RULES.md`（最高优先级）；审美判断写进 `references/TASTE.md` 的 Trigger/Decision/Reason/Evidence/Trade-off；两者都同步进 `DESIGN.md`。
3. 涉及数值 → 改当前方案的 `tokens/<style>.json`，重跑 `render_qss.py --style <style>`。
4. 把纠正记录追加到 `docs/gui-taste/state.md`，格式：`日期 | 用户原话 | 落到哪个文件 | 对应 token/规则 ID`。

不做这一步，下次会话还是会打回原形。

## 交付报告

最终回复按这个顺序：
1. `AUDIT: PASS/FAIL` 与截图路径
2. 本轮违反了哪条、改成什么
3. 本轮回写了哪条规范（如果没有，写「无新增」）
4. 还有哪些没验证到的状态
