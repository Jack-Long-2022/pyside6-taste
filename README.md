# PySide6 品味工坊

把工业软件的审美固化成可复用的 PySide6 GUI 规范。一次写死规则，之后 AI 生成界面时自动带上，不用每次人工纠正。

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

或者跑仓库里的脚本：`.\install.ps1`（默认装到 Codex；`-Target claude` 装 Claude Code，`-Target both` 两个都装）。

重启 Codex，输入 `/skills`，看到 `pyside6-taste` 就成了。

## Claude Code 安装

```bash
git clone --depth 1 https://github.com/Jack-Long-2022/pyside6-taste.git /tmp/pyside6-taste
mkdir -p ~/.claude/skills
cp -R /tmp/pyside6-taste/skills/pyside6-taste ~/.claude/skills/
```

Windows 对应目录是 `%USERPROFILE%\.claude\skills\`。重启后输入 `/skills` 验证。

## 项目级安装（跟着仓库走，团队共享）

把技能目录放进目标项目的 `.claude/skills/`（Claude Code）或 `.agents/skills/`（Codex）并提交 git。别人 clone 后自动就有，不用单独安装。

## 手动安装（没有 git 时）

下载仓库 zip，解压后把 `skills/pyside6-taste/` 整个文件夹复制到上面表格对应的目录。**注意 `SKILL.md` 必须直接位于 `pyside6-taste/` 下**，不要多套一层目录。

## 前置条件

技能脚本需要 Python + PySide6。Windows 上项目实际用的 Python 不一定在 PATH 里——技能会让你用能 `import PySide6` 的那个解释器跑脚本。

## 里面有什么

```
skills/pyside6-taste/
  SKILL.md                  入口：闸门 A 确认风格 → 生成 → 闸门 B 看图验收 → 回写
  references/
    RULES.md                三条硬规则（区块可折叠 / 日志四按钮 / 状态红绿灰）
    TASTE.md                设计判断：触发/决定/理由/证据/代价
    DESIGN.md               控件规格、布局规则、看图清单、禁用清单
    screenshots/            三张 CANoe 基准图（审美来源）
  tokens/theme.json         唯一色值/字号/间距来源（50 token / 48 QSS 规则）
  scripts/
    render_qss.py           token → QSS
    audit.py                硬编码色值、对比度、行高、渐变越界检查
    qt_capture.py           离屏截图 + baseline 对比
  templates/ui/             Collapsible / LogPanel 组件模板，复制到目标工程
  baselines/                已认可的基准截图
```

## 更新

重新跑一遍安装命令即可。想跟着上游走，也可以 clone 仓库后 `git pull` 再复制一次。

## 许可

MIT。
