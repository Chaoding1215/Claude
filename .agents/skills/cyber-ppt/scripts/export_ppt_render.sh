#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
  echo "Usage: $0 <pptx_path> <out_dir> [dpi]" >&2
  exit 2
fi

PPTX_PATH="$(realpath "$1")"
OUT_DIR="$2"
DPI="${3:-144}"

if [ ! -f "$PPTX_PATH" ]; then
  echo "ERROR: PPTX not found: $PPTX_PATH" >&2
  exit 1
fi

command -v libreoffice >/dev/null 2>&1 || { echo "ERROR: libreoffice is required" >&2; exit 1; }
command -v pdftoppm >/dev/null 2>&1 || { echo "ERROR: pdftoppm (poppler-utils) is required" >&2; exit 1; }

mkdir -p "$OUT_DIR"
OUT_DIR="$(realpath "$OUT_DIR")"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

# Use an isolated LibreOffice profile so parallel renders never lock each other
libreoffice \
  "-env:UserInstallation=file://$TMP_DIR/lo_profile" \
  --headless --norestore --nolockcheck \
  --convert-to pdf \
  --outdir "$TMP_DIR" \
  "$PPTX_PATH" >/dev/null

PDF_PATH="$(find "$TMP_DIR" -maxdepth 1 -name '*.pdf' | head -n 1)"
if [ -z "$PDF_PATH" ] || [ ! -f "$PDF_PATH" ]; then
  echo "ERROR: LibreOffice failed to generate PDF from $PPTX_PATH" >&2
  exit 1
fi

pdftoppm -png -r "$DPI" "$PDF_PATH" "$TMP_DIR/slide"

# Rename pdftoppm outputs (slide-1.png / slide-01.png) to Slide1.PNG, Slide2.PNG, ...
# to match export_ppt_render.ps1 PowerPoint naming.
IDX=1
while IFS= read -r img; do
  cp "$img" "$OUT_DIR/Slide${IDX}.PNG"
  IDX=$((IDX + 1))
done < <(find "$TMP_DIR" -maxdepth 1 -name 'slide-*.png' | sort -V)

ls -l "$OUT_DIR"/Slide*.PNG
