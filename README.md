# PySide6 品味工坊

把一套现代 Fluent 风格的审美固化成可复用的 PySide6 GUI 规范。一次写死规则，之后 AI 生成界面时自动带上，不用每次人工纠正。

> 2026-12-07 起基准为 Fluent 现代风（`qfluentwidgets` 控件 + token 语义色）。原先的 CANoe 工业风基准已作废，三条硬规则（折叠 / 日志四按钮 / 状态红绿灰）保留。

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
- **PySide6-Fluent-Widgets**：目标工程若按现行基准生成界面，需 `pip install PySide6-Fluent-Widgets`（GPLv3，内部用免费；商用请换 MIT 的 `FluentQt`）。注意不要和 PyQt 版混装，包名都是 `qfluentwidgets`。

## 里面有什么

```
skills/pyside6-taste/
  SKILL.md                  入口：闸门 A 确认风格 → 生成 → 闸门 B 看图验收 → 回写
  references/
    RULES.md                三条硬规则（区块可折叠 / 日志四按钮 / 状态红绿灰）
    TASTE.md                设计判断：触发/决定/理由/证据/代价
    DESIGN.md               控件规格、布局规则、看图清单、禁用清单
    screenshots/            三张 CANoe 历史参考图（仅供溯源，现行基准为 Fluent）
  tokens/theme.json         唯一色值/字号/间距来源（50 token / 48 QSS 规则）
  scripts/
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
