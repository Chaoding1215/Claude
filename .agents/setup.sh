#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
START_NS="$(date +%s%N 2>/dev/null || echo 0)"

FORCE=0
VERIFY=0
for arg in "$@"; do
  case "$arg" in
    --force) FORCE=1 ;;
    --verify) VERIFY=1 ;;
    -h|--help)
      echo "Usage: bash .agents/setup.sh [--force] [--verify]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 2
      ;;
  esac
done

# 1. System tools (skip apt-get completely when already present)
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

# 2. Python dependencies with fast-path hash + import preflight (<0.2s when warm)
REQ_FILE="$REPO_ROOT/.agents/skills/ppt-master/requirements.txt"
EXTRA_PKGS="cairosvg PyYAML pdfplumber"
CACHE_DIR="$HOME/.cache/antigravity-ppt-pipeline"
STAMP_FILE="$CACHE_DIR/pip.sha256"
mkdir -p "$CACHE_DIR"

if [ -f "$REQ_FILE" ]; then
  CUR_HASH="$(printf '%s\n' "$EXTRA_PKGS" | cat "$REQ_FILE" - | sha256sum | awk '{print $1}')"
else
  CUR_HASH="$(printf '%s\n' "python-pptx Pillow numpy $EXTRA_PKGS" | sha256sum | awk '{print $1}')"
fi

NEED_PIP=1
if [ "$FORCE" -eq 0 ] && [ -f "$STAMP_FILE" ] && [ "$(cat "$STAMP_FILE" 2>/dev/null || true)" = "$CUR_HASH" ]; then
  if python3 -c 'import pptx, pathops, uharfbuzz, cairosvg, yaml, pdfplumber, PIL, numpy, flask, playwright' >/dev/null 2>&1; then
    NEED_PIP=0
  fi
fi

if [ "$NEED_PIP" -eq 1 ]; then
  if [ -f "$REQ_FILE" ]; then
    python3 -m pip install --no-input -q -r "$REQ_FILE" $EXTRA_PKGS
  else
    python3 -m pip install --no-input -q python-pptx Pillow numpy $EXTRA_PKGS
  fi
  printf '%s\n' "$CUR_HASH" > "$STAMP_FILE"
fi

# 3. Node global pptxgenjs (required by cyber-ppt Stage 3) + persistent NODE_PATH
NODE_GLOBAL_ROOT="$(npm root -g)"
if [ "$FORCE" -eq 1 ] || [ ! -d "$NODE_GLOBAL_ROOT/pptxgenjs" ]; then
  npm install -g pptxgenjs --no-audit --no-fund --silent
fi

if [ -f "$HOME/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
else
  touch "$HOME/.bashrc"
fi
NODE_EXPORT="export NODE_PATH=\"${NODE_GLOBAL_ROOT}\${NODE_PATH:+:\$NODE_PATH}\""
grep -qxF "$NODE_EXPORT" "$HOME/.bashrc" || echo "$NODE_EXPORT" >> "$HOME/.bashrc"
export NODE_PATH="${NODE_GLOBAL_ROOT}${NODE_PATH:+:$NODE_PATH}"

# 4. Symlink repository skills into ~/.agents/skills for global discovery
if [ -d "$REPO_ROOT/.agents/skills" ]; then
  mkdir -p "$HOME/.agents/skills"
  for skill_dir in "$REPO_ROOT/.agents/skills"/*/; do
    [ -d "$skill_dir" ] || continue
    skill_name="$(basename "$skill_dir")"
    ln -sfn "$skill_dir" "$HOME/.agents/skills/$skill_name"
  done
fi

# 5. Optional readiness verification summary
if [ "$VERIFY" -eq 1 ]; then
  END_NS="$(date +%s%N 2>/dev/null || echo 0)"
  ELAPSED_MS=0
  if [ "$START_NS" -gt 0 ] && [ "$END_NS" -gt "$START_NS" ]; then
    ELAPSED_MS=$(( (END_NS - START_NS) / 1000000 ))
  fi
  python3 -c 'import pptx, pathops, uharfbuzz, cairosvg, yaml, pdfplumber, PIL, numpy, flask, playwright'
  node -e "require('pptxgenjs')"
  SKILLS="$(ls "$HOME/.agents/skills" 2>/dev/null | tr '\n' ' ')"
  GDRIVE_STATE="unavailable"
  if command -v gdrive >/dev/null 2>&1; then
    gdrive auth status >/dev/null 2>&1 && GDRIVE_STATE="logged_in" || GDRIVE_STATE="not_logged_in"
  fi
  GH_STATE="unavailable"
  if command -v gh >/dev/null 2>&1; then
    gh auth status >/dev/null 2>&1 && GH_STATE="logged_in" || GH_STATE="not_logged_in"
  fi
  echo "[READY] elapsed=${ELAPSED_MS}ms | pip_reinstalled=${NEED_PIP} | skills=[${SKILLS% }] | gdrive=${GDRIVE_STATE} | gh=${GH_STATE}"
  if [ -f "$REPO_ROOT/.agents/CONTEXT_SNAPSHOT.md" ]; then
    echo "[SNAPSHOT] $REPO_ROOT/.agents/CONTEXT_SNAPSHOT.md"
  fi
fi
