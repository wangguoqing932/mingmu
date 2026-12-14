#!/usr/bin/env bash
# Convert outputs/paper/*.docx to PDF with LibreOffice (run from Git Bash at the project root).
#
# Why a shell script: LibreOffice aborts (0xC0000409) when it is started from inside a Python
# process on this machine and when its working directory is the Chinese-named project path,
# but converts normally from Git Bash inside an ASCII-only scratch directory with a private
# profile. scripts/build_manuscript.py therefore skips the PDF and points here.
#
#   bash scripts/to_pdf.sh                       # the manuscript (default)
#   bash scripts/to_pdf.sh <name> [<name> ...]   # any outputs/paper/<name>.docx
set -euo pipefail
# BUILD-04: the caller's PATH can arrive trimmed (the build previously died on a bare
# `dirname`), so put Git Bash's own utilities back in front before using dirname/cygpath.
export PATH=/usr/bin:/bin:$PATH

# Resolve the repository root without calling external dirname (absent from some
# minimal Git Bash PATHs). Works for "bash scripts/to_pdf.sh" and an absolute path.
SCRIPT_DIR="${BASH_SOURCE[0]%/*}"
if [ "$SCRIPT_DIR" = "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="."
fi
cd "$SCRIPT_DIR/.."
ROOT="$(pwd)"
SRC="$ROOT/outputs/paper"
WORK="$LOCALAPPDATA/Temp/mingmu_build"
PROFILE="file:///$(cygpath -m "$LOCALAPPDATA")/Temp/lo_profile_mingmu"
SOFFICE="/c/Program Files/LibreOffice/program/soffice.com"
[ -x "$SOFFICE" ] || { echo "LibreOffice not found at $SOFFICE" >&2; exit 1; }
mkdir -p "$WORK"
[ $# -gt 0 ] || set -- manuscript_en_formatted
for name in "$@"; do
  [ -f "$SRC/$name.docx" ] || { echo "missing $SRC/$name.docx" >&2; exit 1; }
  cp "$SRC/$name.docx" "$WORK/$name.docx"
  rm -f "$WORK/$name.pdf"
  ( cd "$WORK" && "$SOFFICE" "-env:UserInstallation=$PROFILE" --headless --norestore \
      --convert-to pdf --outdir "$(cygpath -w "$WORK")" "$(cygpath -w "$WORK/$name.docx")" >/dev/null 2>&1 )
  for _ in $(seq 1 60); do [ -s "$WORK/$name.pdf" ] && break; sleep 1; done
  [ -s "$WORK/$name.pdf" ] || { echo "PDF not produced for $name" >&2; exit 1; }
  cp "$WORK/$name.pdf" "$SRC/$name.pdf"
  KB=$(( $(stat -c %s "$WORK/$name.pdf") / 1024 ))
  echo "[pdf] $SRC/$name.pdf (${KB} KB)"
  if [ "$name" = "manuscript_en_formatted" ]; then
    cp "$WORK/$name.pdf" "$ROOT/outputs/submission/manuscript_en.pdf"
    echo "[pdf] copied to outputs/submission/manuscript_en.pdf"
  fi
done
