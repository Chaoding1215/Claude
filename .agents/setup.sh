#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# 1. Install required system tools (LibreOffice Impress, Poppler, Pandoc, FFmpeg)
MISSING_APT=()
command -v libreoffice >/dev/null 2>&1 || MISSING_APT+=(libreoffice-impress)
command -v pdftoppm >/dev/null 2>&1 || MISSING_APT+=(poppler-utils)
command -v pandoc >/dev/null 2>&1 || MISSING_APT+=(pandoc)
command -v ffmpeg >/dev/null 2>&1 || MISSING_APT+=(ffmpeg)

if [ "${#MISSING_APT[@]}" -gt 0 ]; then
  SUDO=""
  if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
    SUDO="sudo"
  fi
  $SUDO DEBIAN_FRONTEND=noninteractive apt-get update -qq
  $SUDO DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_APT[@]}"
fi

# 2. Install Python dependencies for ppt-master, cyber-ppt, and distill-slide-style
REQ_FILE="$REPO_ROOT/.claude/skills/ppt-master/requirements.txt"
if [ -f "$REQ_FILE" ]; then
  python3 -m pip install --no-input -q -r "$REQ_FILE" cairosvg PyYAML pdfplumber
else
  python3 -m pip install --no-input -q python-pptx Pillow numpy cairosvg PyYAML pdfplumber
fi

# 3. Install PptxGenJS globally (required by cyber-ppt Stage 3) and persist NODE_PATH
NODE_GLOBAL_ROOT="$(npm root -g)"
if [ ! -d "$NODE_GLOBAL_ROOT/pptxgenjs" ]; then
  npm install -g pptxgenjs --no-audit --no-fund --silent
fi

if [ -f "$HOME/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
else
  touch "$HOME/.bashrc"
fi
NODE_EXPORT="export NODE_PATH=\"${NODE_GLOBAL_ROOT}\${NODE_PATH:+:\$NODE_PATH}\""
grep -qxF "$NODE_EXPORT" "$HOME/.bashrc" || echo "$NODE_EXPORT" >> "$HOME/.bashrc"

# 4. Symlink repository skills into ~/.agents/skills and ~/.claude/skills
if [ -d "$REPO_ROOT/.claude/skills" ]; then
  mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills"
  for skill_dir in "$REPO_ROOT/.claude/skills"/*/; do
    [ -d "$skill_dir" ] || continue
    skill_name="$(basename "$skill_dir")"
    ln -sfn "$skill_dir" "$HOME/.agents/skills/$skill_name"
    ln -sfn "$skill_dir" "$HOME/.claude/skills/$skill_name"
  done
fi
