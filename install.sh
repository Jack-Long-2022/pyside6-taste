#!/usr/bin/env bash
# PySide6 Taste - install for Codex / Claude Code on macOS / Linux / WSL
set -euo pipefail

TARGET="${1:-codex}"   # codex | claude | both
REPO="https://github.com/Jack-Long-2022/pyside6-taste.git"
TMP="$(mktemp -d)"

echo "Downloading skill..."
git clone --depth 1 "$REPO" "$TMP/repo"
if [ ! -f "$TMP/repo/skills/pyside6-taste/SKILL.md" ]; then
  echo "Download failed: SKILL.md not found. Check git/network and retry." >&2
  exit 1
fi

install_to() {
  local dst="$1"
  mkdir -p "$(dirname "$dst")"
  rm -rf "$dst"
  cp -R "$TMP/repo/skills/pyside6-taste" "$dst"
  echo "Installed: $dst"
}

case "$TARGET" in
  codex)  install_to "$HOME/.agents/skills/pyside6-taste" ;;
  claude) install_to "$HOME/.claude/skills/pyside6-taste" ;;
  both)   install_to "$HOME/.agents/skills/pyside6-taste"
          install_to "$HOME/.claude/skills/pyside6-taste" ;;
  *) echo "Usage: $0 [codex|claude|both]" >&2; exit 1 ;;
esac

rm -rf "$TMP"
echo "Done. Restart your agent and run /skills to verify."
