#!/usr/bin/env bash
# 明目：全产物重建流水线（每一步失败即停，绝不继续）
# 用法: bash scripts/build_all.sh
set -euo pipefail

cd "$(dirname "$0")/.."
ROOT="$(pwd)"
echo "=== 工作区: $ROOT ==="

VENV=".venv/Scripts/python.exe"
# venv 无 python-docx，docx 相关必须用系统 python
SYSPY="python"

step() { echo ""; echo "--- $1 ---"; }

step "1/9 装配英文主稿（分节 -> manuscript.en.md）"
$VENV -X utf8 scripts/assemble_manuscript.py

step "2/9 门禁 87 项"
$VENV -X utf8 scripts/gate_review_revision.py | tail -3

step "3/9 数字审计 44 项"
$VENV -X utf8 scripts/audit_claims_vs_artifacts.py | tail -3

step "4/9 生成英文 docx"
$SYSPY -X utf8 scripts/make_docx.py

step "5/9 生成中文 docx"
$SYSPY -X utf8 scripts/make_docx.py zh

step "6/9 生成补充材料 docx"
$SYSPY -X utf8 scripts/build_supplementary_docx.py

step "7/9 生成回复信与封面信 docx"
$SYSPY -X utf8 scripts/build_letters_docx.py

step "8/9 转 PDF"
bash scripts/to_pdf.sh manuscript_en_formatted manuscript_cn_formatted supplementary_material_en response_to_reviewers cover_letter_revision

step "9/9 同步到投稿包"
cp outputs/paper/manuscript_en_formatted.docx outputs/submission/UPLOAD_SET/01_Manuscript/manuscript_en.docx
cp outputs/paper/manuscript_en_formatted.pdf  outputs/submission/UPLOAD_SET/01_Manuscript/manuscript_en.pdf
cp outputs/paper/supplementary_material_en.docx outputs/submission/UPLOAD_SET/03_Supplementary/supplementary_material_en.docx
cp outputs/paper/supplementary_material_en.pdf  outputs/submission/UPLOAD_SET/03_Supplementary/supplementary_material_en.pdf
cp outputs/submission/response_to_reviewers.docx outputs/submission/UPLOAD_SET/04_Response/response_to_reviewers.docx
cp outputs/paper/response_to_reviewers.pdf      outputs/submission/UPLOAD_SET/04_Response/response_to_reviewers.pdf
cp outputs/submission/cover_letter_revision.docx outputs/submission/UPLOAD_SET/04_Response/cover_letter_revision.docx
cp outputs/paper/cover_letter_revision.pdf      outputs/submission/UPLOAD_SET/04_Response/cover_letter_revision.pdf

echo ""
echo "=== 构建完成 ==="
ls -l --time-style=+%H:%M outputs/submission/UPLOAD_SET/01_Manuscript/ \
      outputs/submission/UPLOAD_SET/03_Supplementary/ \
      outputs/submission/UPLOAD_SET/04_Response/
