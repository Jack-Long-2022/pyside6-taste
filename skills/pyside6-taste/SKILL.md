---
name: pyside6-taste
description: 当用户要生成、改造或评审 PySide6/Qt Widgets 桌面 GUI 的界面样式时触发。把已固化的工业软件审美（CANoe 基准）稳定复现：先确认风格 brief，再从 token 生成 QSS，离屏截图逐项验收，人工纠正回写规范。
---

# PySide6 Taste

把审美变成可复用的工程约束。基准来自 `references/screenshots/` 三张 CANoe 界面截图。

## 开始前必读

0. `references/RULES.md` — 三条硬规则（区块可折叠 / 日志配四按钮 / 状态红绿灰），最高优先级
1. `references/TASTE.md` — 设计决定及其理由（Trigger/Decision/Reason/Evidence/Trade-off）
2. `references/DESIGN.md` — 组件规格、布局规则、禁用清单
3. `tokens/theme.json` — 唯一色值/字号/间距来源

不要凭记忆做界面。每次都读这三个文件。

## 闸门 A：先锁风格，再写代码

在写任何 UI 代码之前，输出一份简短的**风格 brief** 给用户确认：
- 用哪一层级结构（Ribbon / 左树 + 主表 / 对话框）
- 用哪些语义标记（primary / file / secondary / divider）
- 明确说明将禁用清单里的哪些项

**用户确认前不许写 UI 代码。** 确认后把 brief 记入项目 `docs/gui-taste/state.md`，中断后续跑从这里恢复。若该文件的「风格 brief」已存在且标为已确认，直接复用，不再重复询问。

## 实现

1. 先定位本技能目录（下称 `<skill-dir>`）：就是**本 `SKILL.md` 所在的那个文件夹的绝对路径**。下文所有 `<skill-dir>` 都要替换成这个真实路径再执行，不要原样照抄，也不要写死任何工具专属目录（不同工具的安装位置不一样）。

2. 在项目根目录生成样式（用能 `import PySide6` 的那个 Python；Windows 上不一定是PATH里的 `python`）：
   ```bash
   python "<skill-dir>/scripts/render_qss.py" --out theme.qss
   ```
3. 程序启动时加载：`app.setStyleSheet(Path("theme.qss").read_text(encoding="utf-8"))`
4. 主窗口 `setObjectName("app")`；特殊状态用 `setProperty("role", ...)`，见 `DESIGN.md` 第 1 节。
5. 布局用 `QVBoxLayout` / `QHBoxLayout` / `QSplitter`，间距只取 `space` token（2/4/8/12/16/24）。
6. 禁止在业务代码里出现色值、字号、间距字面量。`QSS` 里也不许手写数值——改 `theme.json` 再生成。

## 闸门 B：看图验收

按顺序跑，不过就改，最多 3 轮；3 轮仍不过就停下来报告，不要硬交付。

```bash
python "<skill-dir>/scripts/audit.py" --root .
uv run --with PySide6 python "<skill-dir>/scripts/qt_capture.py"
```

- `audit.py`：确定性检查（硬编码色值/字号、对比度、行高、渐变范围、theme 是否过期）。
- `qt_capture.py`：截图到 `scratch/.qt-screenshots/`。在业务脚本里调用 `capture_widget(window, "main", size=(1280, 800))` 抓主窗口，再用 `capture_states()` 抓关键状态。
  **Windows 坑**：不要用 `QT_QPA_PLATFORM=offscreen`，它缺中文字体，会把中文渲染成方框。用原生平台 + `Qt.WA_DontShowOnScreen`，既不弹窗又能正确渲染中文（已在 2026-12-07 实测确认）。
- 然后**读截图**，逐条对照 `DESIGN.md` 第 5 节清单。有 baseline 时用 `compare_to_baseline()` 算变化像素比例。

## 纠正回写（这是「一次固化」的关键）

用户每指出一处不对、或明确接受一项待确认决策，都按同一流程落盘——**接受和纠正同等对待，不落盘等于没固化**：
1. 判断是新原则还是已有原则被违反。
2. 新原则 → 用户明确要求的全局硬规则写进 `references/RULES.md`（最高优先级）；审美判断写进 `references/TASTE.md` 的 Trigger/Decision/Reason/Evidence/Trade-off；两者都同步进 `DESIGN.md`。
3. 涉及数值 → 改 `tokens/theme.json`，重跑 `render_qss.py`。
4. 把纠正记录追加到 `docs/gui-taste/state.md`，格式：`日期 | 用户原话 | 落到哪个文件 | 对应 token/规则 ID`。

不做这一步，下次会话还是会打回原形。

## 交付报告

最终回复按这个顺序：
1. `AUDIT: PASS/FAIL` 与截图路径
2. 本轮违反了哪条、改成什么
3. 本轮回写了哪条规范（如果没有，写「无新增」）
4. 还有哪些没验证到的状态
