#!/usr/bin/env bash
# 把裁定表 xlsx 转成 PDF（与 scripts/to_pdf.sh 同一套规避手法）
#
# LibreOffice 在本机从中文路径工作目录、或从 Python 进程内启动会崩（0xC0000409），
# 因此必须在 ASCII 临时目录、用私有 profile、以 soffice.com（控制台版）运行。
#
#   bash scripts/adjudication_to_pdf.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$LOCALAPPDATA/Temp/mingmu_adjudication"
PROFILE="file:///$(cygpath -m "$LOCALAPPDATA")/Temp/lo_profile_mingmu"
SOFFICE="/c/Program Files/LibreOffice/program/soffice.com"
[ -x "$SOFFICE" ] || { echo "LibreOffice not found at $SOFFICE" >&2; exit 1; }
mkdir -p "$WORK"

for name in "裁定表_评分人1" "裁定表_评分人2" "裁定表_评分人3"; do
  src="$ROOT/$name.xlsx"
  [ -f "$src" ] || { echo "missing $src" >&2; exit 1; }
  cp "$src" "$WORK/rater.xlsx"          # ASCII 文件名，避免中文字体/路径问题
  rm -f "$WORK/rater.pdf"
  ( cd "$WORK" && "$SOFFICE" "-env:UserInstallation=$PROFILE" --headless --norestore \
      --convert-to pdf --outdir "$(cygpath -w "$WORK")" "$(cygpath -w "$WORK/rater.xlsx")" >/dev/null 2>&1 )
  for _ in $(seq 1 60); do [ -s "$WORK/rater.pdf" ] && break; sleep 1; done
  [ -s "$WORK/rater.pdf" ] || { echo "PDF not produced for $name" >&2; exit 1; }
  cp "$WORK/rater.pdf" "$ROOT/$name.pdf"
  KB=$(( $(stat -c %s "$ROOT/$name.pdf") / 1024 ))
  echo "[pdf] $name.pdf (${KB} KB)"
done
