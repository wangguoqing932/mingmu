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
cp docs/manuscript_supplementary/methodology_provenance_table.en.md "$REL/docs/manuscript_supplementary/"
cp docs/manuscript_supplementary/reference_grading_dossier.md "$REL/docs/manuscript_supplementary/"
mkdir -p "$REL/outputs"
cp outputs/reference_grading_dossier.json "$REL/outputs/"
mkdir -p "$REL/scripts"
cp scripts/verify_reviewer_manifest.py "$REL/scripts/"
# FULLTABLE-POINTER: the manuscript table note names outputs/tables/<file>.md.  Keep
# those bytes at the same archive-relative path so the note resolves inside the zip;
# reviewer_package/tables/ carries the manifest-listed copies.
mkdir -p "$REL/outputs/tables"
cp outputs/tables/table1_registry.md outputs/tables/table2_rules.md \
   outputs/tables/table3_validation.md outputs/tables/rule_list.csv \
   outputs/tables/table6_performance.md \
   outputs/tables/table7_failure_root_cause.md "$REL/outputs/tables/"
cp docs/review_2026_12/C5_COMMERCIAL_DB_COMPARISON.md "$REL/docs/review_2026_12/"
# C5-S9-EVIDENCE-PATHS: keep the release layout identical to the repository so
# the paths quoted by S9/C5 (`docs/review_2026_12/data_collection/...`) resolve
# inside the archive. The old flat copies at docs/review_2026_12/ and
# docs/review_2026_12/micromedex_raw/ were removed to avoid a second, stale path.
mkdir -p "$REL/docs/review_2026_12/data_collection/micromedex_raw"
cp docs/review_2026_12/data_collection/C5_commercial_db_query_sheet_filled.csv "$REL/docs/review_2026_12/data_collection/"
cp docs/review_2026_12/data_collection/lexicomp_7cases_2026-12-10.json "$REL/docs/review_2026_12/data_collection/"
cp docs/review_2026_12/data_collection/micromedex_raw/*.csv "$REL/docs/review_2026_12/data_collection/micromedex_raw/" 2>/dev/null || true
cp docs/review_2026_12/data_collection/micromedex_raw/*.json "$REL/docs/review_2026_12/data_collection/micromedex_raw/" 2>/dev/null || true
cp docs/review_2026_12/data_collection/micromedex_raw/*.jsonl "$REL/docs/review_2026_12/data_collection/micromedex_raw/" 2>/dev/null || true
cp docs/review_2026_12/data_collection/micromedex_raw/*.png "$REL/docs/review_2026_12/data_collection/micromedex_raw/" 2>/dev/null || true
rm -f "$REL/docs/review_2026_12/C5_commercial_db_query_sheet_filled.csv"
rm -rf "$REL/docs/review_2026_12/micromedex_raw"

echo "--- 镜像：release 里凡与仓库同路径的文件一律刷新为仓库现行版本 ---"
# 2026-12-09 之前只同步 S9 与 C5 材料，release 里的聚合结果、数字来源文档与脚本、
# 内嵌 reviewer_package 的门禁脚本副本因此停在旧版（审稿人复跑门禁会得到 86/1）。
# 脱敏语料（evidence_chunks.jsonl）与包内自带的说明文件不属镜像范围。
python -X utf8 - "$REL" <<'PY'
import filecmp, shutil, sys
from pathlib import Path
rel = Path(sys.argv[1])
skip = {"README.md", "data/seed/evidence_chunks.jsonl"}
n = 0
for f in sorted(p for p in rel.rglob("*") if p.is_file()):
    r = f.relative_to(rel).as_posix()
    if r in skip or f.suffix == ".zip":
        continue
    src = Path(r)
    if src.is_file() and not filecmp.cmp(f, src, shallow=False):
        shutil.copy2(src, f)
        print("  刷新", r)
        n += 1
print(f"  共刷新 {n} 个文件")
PY

echo "--- 重新打包 ---"
# Single source of truth for the archive: build_release_zip.py writes the neutral
# root name and the UPLOAD_SET copy; do not call make_archive here with the old
# internal directory name (RESPONSE-04).
python -X utf8 scripts/build_release_zip.py

echo ""
echo "=== release 同步完成 ==="
ls -l --time-style=+%H:%M outputs/submission/UPLOAD_SET/03_Supplementary/
