# PySide6 品味工坊

把审美固化成可复用的 PySide6 GUI 规范。一次写死规则，之后 AI 生成界面时自动带上，不用每次人工纠正。

**两套风格并存，装一次就有两个选择：**

| | 方案A 工业风 | 方案B Fluent 现代风（默认） |
|---|---|---|
| 观感 | 白底直角卡片、密度优先，CANoe 式工程软件质感（模式显式、处理链可见、多视图同步、过滤分层） | 圆角、图标、动效，现代桌面应用质感 |
| 依赖 | 纯 PySide6，**零第三方依赖** | `pip install PySide6-Fluent-Widgets`（GPLv3） |
| 生成 | `render_qss.py --style industrial` | `render_qss.py --style fluent` |

**没装 Fluent 包时自动降级方案A**：技能会先探测 `import qfluentwidgets`，导入失败就按工业风做，并提示你装包后可切 Fluent。人工选择也一样：闸门 A 里直接说「用方案A」或「用方案B」。[通用硬规则](skills/pyside6-taste/references/RULES.md)涵盖布局与可达性、状态与操作语义、任务与编辑闭环、控件与输入契约，两套方案同等生效。

## 先搞清楚装什么

WorkBuddy 插件包（带 `.codebuddy-plugin` 的那种）只有 WorkBuddy 认，Claude Code 和 Codex 都不认。

**本仓库的 `skills/pyside6-taste/` 是通用 Agent Skills 格式**——Claude Code、Codex、Cursor 读的是同一份 `SKILL.md`。要装的是这个目录，不是插件包。

| 工具 | 全局技能目录（装到这里） |
|---|---|
| Claude Code | `~/.claude/skills/pyside6-taste/` |
| Codex | `~/.agents/skills/pyside6-taste/` |

## Codex 一键安装（另一台 Windows 电脑）

打开 PowerShell，整段复制执行：

```powershell
$tmp = Join-Path $env:TEMP "pyside6-taste-install"
git clone --depth 1 https://github.com/Jack-Long-2022/pyside6-taste.git $tmp
$dst = Join-Path $env:USERPROFILE ".agents\skills\pyside6-taste"
New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
Copy-Item -Recurse "$tmp\skills\pyside6-taste" $dst
Remove-Item -Recurse -Force $tmp
```

或者跑仓库里的脚本。PowerShell 默认拦本地脚本，用这条绕过：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

默认装到 Codex；`-Target claude` 装 Claude Code，`-Target both` 两个都装。

重启 Codex，输入 `/skills`（或输入 `$` 看技能列表），看到 `pyside6-taste` 就成了。

## 装完怎么用

不用记命令。直接对 Codex 说「帮我做个 PySide6 的配置界面」「按我的 GUI 规则评审这个窗口」——描述匹配时技能会自动加载。想手动指定，输入 `$pyside6-taste`（Codex）或 `/pyside6-taste`（Claude Code）。

加载后它会：先让你确认一份简短风格 brief，确认了才写 UI 代码 → 从 token 生成 QSS → 跑审计 → 离屏截图逐项验收。**你每纠正一次，它就把那一条回写进规则文件，下次不用重讲**——这是这套东西的核心，别跳过回写。

## CANoe 品味调研与规则来源

[CANoe UI 交互界面深度调研](docs/gui-taste/canoe-ui-research.md) 基于 Vector 官方产品资料、Quick Tips（CANoe 19 Dashboard 布局、窗口同步、早期过滤、Protocol Monitor）、Support KB 与社区反馈，逐项对照本工程并说明「已借鉴 / 缺口 / 不借鉴」。由此固化的通用硬规则见 `RULES.md` 第 14–20 条，方案A 的具体形态见 `TASTE.md` A5–A9、`DESIGN.md` 第 7 节与 `tokens/industrial.json`。

## 跨项目复用排版经验

先按 [设计判断第 16 条](skills/pyside6-taste/references/TASTE.md#16-信息密集时靠对齐和留白建立秩序两套方案共用) 确定用户先看什么、接着看什么。配置页可以沿输入顺序排列字段，结果页可以让结论和支持它的证据相邻。根据内容选择布局，下面的示例展示其中一种数据阅读场景。

## 运行浅色排版示例

在仓库根目录运行 `python skills/pyside6-taste/scripts/layout_demo.py --style fluent`。使用原生控件时把 `fluent` 换成 `industrial`。加上 `--capture` 可将截图保存到 `scratch/.qt-screenshots/`。

输入“出口”筛选测点，选中一行查看右侧统计和下方趋势。拖动分隔线或收起详情，观察表格如何利用空出的空间。

接入自己的页面时，先按选定主题生成 QSS，再参考示例的 `configure_table` 和 `reading_item` 设置表头、行高和数值列。把筛选条放在表格上方，选择变化时用同一对象标识更新详情和趋势。按 `DESIGN.md` 第 5a 节检查实际数据和窗口缩放。

## Claude Code 安装

macOS / Linux / WSL：

```bash
git clone --depth 1 https://github.com/Jack-Long-2022/pyside6-taste.git /tmp/pyside6-taste
mkdir -p ~/.claude/skills
cp -R /tmp/pyside6-taste/skills/pyside6-taste ~/.claude/skills/
```

Windows（PowerShell）：

```powershell
git clone --depth 1 https://github.com/Jack-Long-2022/pyside6-taste.git "$env:TEMP\pyside6-taste"
$dst = "$env:USERPROFILE\.claude\skills\pyside6-taste"
New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
Copy-Item -Recurse "$env:TEMP\pyside6-taste\skills\pyside6-taste" $dst
```

重启后输入 `/skills` 验证。

## 项目级安装（跟着仓库走，团队共享）

把技能目录放进目标项目的 `.claude/skills/`（Claude Code）或 `.agents/skills/`（Codex）并提交 git。别人 clone 后自动就有，不用单独安装。

## 手动安装（没有 git 时）

下载 zip：`https://github.com/Jack-Long-2022/pyside6-taste/archive/refs/heads/main.zip`

解压后把 `skills/pyside6-taste/` 整个文件夹复制到上面表格对应的目录。**注意 `SKILL.md` 必须直接位于 `pyside6-taste/` 下**，不要多套一层目录——多一层技能不会被识别。

## 前置条件

- **git**：一键安装和脚本安装都要用它下载仓库。没有 git 就走上面的手动 zip 安装。
- **Python + PySide6**：只有真要生成 QSS 和截图验收时才需要。Windows 上项目实际用的 Python 不一定在 PATH 里——技能会让你用能 `import PySide6` 的那个解释器跑脚本。只让 AI 评审代码、不跑脚本的话，不用装。
- **PySide6-Fluent-Widgets（可选）**：只有选方案B Fluent 风才需要，`pip install PySide6-Fluent-Widgets`（GPLv3，内部用免费；商用请换 MIT 的 `FluentQt`）。注意不要和 PyQt 版混装，包名都是 `qfluentwidgets`。不装也能用——自动走方案A 工业风，零依赖。

## 里面有什么

```
skills/pyside6-taste/
  SKILL.md                  入口：闸门 A 确认风格 → 生成 → 闸门 B 看图验收 → 回写
  references/
    RULES.md                通用硬规则（布局、状态、操作、任务闭环与输入契约）
    TASTE.md                设计判断：触发/决定/理由/证据/代价
    DESIGN.md               控件规格、布局规则、看图清单、禁用清单
    screenshots/            三张 CANoe 历史参考图（方案A 工业风基准来源）
  tokens/fluent.json       方案B Fluent 现代风 token（默认；50 token / 48 QSS 规则）
  tokens/industrial.json   方案A 工业风 token（零依赖；48 QSS 规则）
  scripts/
    layout_demo.py          浅色排版示例，支持筛选、选行、详情和趋势联动
    render_qss.py           token → QSS
    audit.py                硬编码色值、对比度、行高、渐变越界检查
    qt_capture.py           离屏截图 + baseline 对比
  templates/ui/             Collapsible / LogPanel 组件模板，复制到目标工程
  baselines/                已认可的 Fluent 基准截图（真实工程验收通过）
```

## 更新

重新跑一遍安装命令即可。想跟着上游走，也可以 clone 仓库后 `git pull` 再复制一次。

## 许可

MIT。
