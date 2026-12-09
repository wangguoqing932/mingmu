#!/usr/bin/env bash
# 明目：同步 release 包（S9 与 C5 材料进 release 目录后重新打包）
# 用法: bash scripts/sync_release.sh
set -euo pipefail

cd "$(dirname "$0")/.."
ROOT="$(pwd)"
REL="outputs/release/mingmu-release-v2.4"

if [ ! -d "$REL" ]; then
  echo "跳过：release 目录不存在 ($REL)"
  exit 0
fi

echo "--- 复制 S9 与 C5 材料进 release ---"
cp docs/manuscript_supplementary/S9_commercial_db_comparison.md "$REL/docs/manuscript_supplementary/"
cp docs/review_2026_12/C5_COMMERCIAL_DB_COMPARISON.md "$REL/docs/review_2026_12/"
cp docs/review_2026_12/data_collection/C5_commercial_db_query_sheet_filled.csv "$REL/docs/review_2026_12/"
mkdir -p "$REL/docs/review_2026_12/micromedex_raw"
cp docs/review_2026_12/data_collection/micromedex_raw/*.csv "$REL/docs/review_2026_12/micromedex_raw/" 2>/dev/null || true
cp docs/review_2026_12/data_collection/micromedex_raw/*.json "$REL/docs/review_2026_12/micromedex_raw/" 2>/dev/null || true
cp docs/review_2026_12/data_collection/micromedex_raw/*.jsonl "$REL/docs/review_2026_12/micromedex_raw/" 2>/dev/null || true

echo "--- 重新打包 ---"
rm -f outputs/release/mingmu-release-v2.4.zip
python -X utf8 -c "
import shutil, os
os.chdir('outputs/release')
shutil.make_archive('mingmu-release-v2.4', 'zip', '.', 'mingmu-release-v2.4')
print('repacked')
"

echo "--- 同步到投稿包 ---"
cp outputs/release/mingmu-release-v2.4.zip outputs/submission/UPLOAD_SET/03_Supplementary/mingmu-release-v2.4.zip

echo ""
echo "=== release 同步完成 ==="
ls -l --time-style=+%H:%M outputs/submission/UPLOAD_SET/03_Supplementary/
