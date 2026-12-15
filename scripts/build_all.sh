#!/usr/bin/env bash
# 明目：全产物重建流水线（每一步失败即停，绝不继续）
# 用法: bash scripts/build_all.sh
set -euo pipefail

# Resolve the repository root without calling external dirname (absent from some
# minimal Git Bash PATHs). Works for "bash scripts/build_all.sh" and an absolute path.
SCRIPT_DIR="${BASH_SOURCE[0]%/*}"
if [ "$SCRIPT_DIR" = "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="."
fi
cd "$SCRIPT_DIR/.."
ROOT="$(pwd)"
echo "=== 工作区: $ROOT ==="

# Windows/管道下强制 UTF-8，避免 gate/audit 的 print 在重定向或管道里
# 因编码/控制台句柄抛 OSError [Errno 22]（BUILD-ERR-01）。
export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1

VENV=".venv/Scripts/python.exe"
if [ ! -x "$VENV" ]; then
  echo "[FATAL] venv interpreter not found or not executable: $ROOT/$VENV" >&2
  echo "[FATAL] Create it first (python -m venv .venv) or run from the project root;" >&2
  echo "        refusing to fall back silently to an unpinned interpreter." >&2
  exit 1
fi
# venv 无 python-docx，docx 相关必须用系统 python
SYSPY="python"

step() { echo ""; echo "--- $1 ---"; }

# Print only the last 3 lines of a step's log without external tail/sed.
# The step writes to a real file (not a pipe), so a console-handle write error
# cannot surface as OSError [Errno 22]; the log is removed by the same Python call.
run_step_tail3() {
  local log="outputs/.build_step.log" rc=0
  set +e
  "$@" >"$log" 2>&1
  rc=$?
  set -e
  "$VENV" -X utf8 -c 'import os, sys; p=sys.argv[1]; d=open(p, encoding="utf-8", errors="replace").read().splitlines(); print("\n".join(d[-3:])); os.unlink(p)' "$log"
  return "$rc"
}

step "1/9 装配英文主稿（分节 -> manuscript.en.md）"
$VENV -X utf8 scripts/assemble_manuscript.py

step "1a/9 派生扩展敏感性分析（开发集重叠、仅升不降、途径失配、覆盖、参考重置）"
$VENV -X utf8 scripts/derive_extension_analyses.py

step "1b/9 生成 Frontiers 投稿表单快照（从主稿派生，不手工粘贴旧 methods）"
# FRONTIERS-FORM-STALE: the form fields are derived from outputs/paper/manuscript.en.md;
# no other step refreshed outputs/submission/frontiers_upload/_form_fields.json, so a
# full rebuild left the form at an older manuscript. The script refuses to write a
# snapshot lacking the corrected claims and fails the build instead.
$SYSPY -X utf8 scripts/build_frontiers_form_fields.py

step "1c/9 参考级别三角化与错分敏感性（S11 §4.1/§5.1）"
$VENV -X utf8 scripts/derive_reference_triangulation.py

step "2/9 门禁 117 项"
run_step_tail3 $VENV -X utf8 scripts/gate_review_revision.py

step "3/9 数字审计 77 项"
run_step_tail3 $VENV -X utf8 scripts/audit_claims_vs_artifacts.py

step "4/9 生成英文 docx"
$SYSPY -X utf8 scripts/make_docx.py

step "4b/9 生成 tracked changes 与 redline，并验证 accept-all 等于定稿"
# D18: both marked copies are rebuilt from the current final, then the verifier
# requires the accept-all tracked text to equal the final manuscript.
$SYSPY -X utf8 scripts/make_tracked_changes.py   outputs/paper/manuscript_en_polished.docx   outputs/paper/manuscript_en_formatted.docx   outputs/paper/manuscript_en_tracked_changes.docx
$SYSPY -X utf8 scripts/make_redline.py   outputs/paper/manuscript_en_tracked_changes.docx   outputs/paper/manuscript_en_redline.docx
run_step_tail3 $SYSPY -X utf8 scripts/verify_tracked_equals_final.py

step "5/9 生成中文 docx"
$SYSPY -X utf8 scripts/make_docx.py zh
# BUILD-05 guard: the 05:17 artifact repeated "评分评估运行于" because it was
# rendered from a stale source; fail the build if the fresh render repeats a
# 4+ character CJK phrase back-to-back.
$SYSPY -X utf8 scripts/check_docx_duplicates.py outputs/paper/manuscript_cn_formatted.docx

step "6/9 生成补充材料 docx"
$SYSPY -X utf8 scripts/build_supplementary_docx.py

step "7/9 生成回复信与封面信 docx"
$SYSPY -X utf8 scripts/build_letters_docx.py

step "8/9 转 PDF"
# Use the running bash binary, not a bare `bash` lookup: minimal Git Bash PATHs
# in this environment have no bash on PATH (BUILD-06: line 72 -> "bash: command
# not found"). to_pdf.sh uses pipefail, so sh is not a valid substitute.
"$BASH" scripts/to_pdf.sh manuscript_en_formatted manuscript_cn_formatted manuscript_en_tracked_changes manuscript_en_redline supplementary_material_en response_to_reviewers cover_letter_revision

step "9/9 同步到投稿包"
# BUILD-ERR-08: do not call bare cp.  Minimal Git Bash PATHs in this environment
# have no coreutils on PATH (BUILD-06 was the same failure for bash: line 72 ->
# "bash: command not found"); the venv interpreter is already required above and
# shutil.copy2 gives the same metadata-preserving copy.
copy() {
  "$VENV" -X utf8 -c 'import shutil, sys; shutil.copy2(sys.argv[1], sys.argv[2])' "$1" "$2"
}
copy outputs/paper/manuscript_en_formatted.docx outputs/submission/UPLOAD_SET/01_Manuscript/manuscript_en.docx
copy outputs/paper/manuscript_en_formatted.pdf  outputs/submission/UPLOAD_SET/01_Manuscript/manuscript_en.pdf
# UPLOAD-TRACKED-CHANGES-STALE: 05 must be refreshed from the same render, not
# left at an older copy; the check below then verifies the *packaged* tracked
# file against the *packaged* final, so a stale 05 fails the build.
copy outputs/paper/manuscript_en_tracked_changes.docx outputs/submission/UPLOAD_SET/05_Tracked_changes/manuscript_en_tracked_changes.docx
copy outputs/paper/manuscript_en_tracked_changes.pdf  outputs/submission/UPLOAD_SET/05_Tracked_changes/manuscript_en_tracked_changes.pdf
copy outputs/paper/manuscript_en_redline.docx outputs/submission/UPLOAD_SET/05_Tracked_changes/manuscript_en_redline.docx
copy outputs/paper/manuscript_en_redline.pdf  outputs/submission/UPLOAD_SET/05_Tracked_changes/manuscript_en_redline.pdf
run_step_tail3 $SYSPY -X utf8 scripts/verify_tracked_equals_final.py outputs/submission/UPLOAD_SET/05_Tracked_changes/manuscript_en_tracked_changes.docx outputs/submission/UPLOAD_SET/01_Manuscript/manuscript_en.docx
copy outputs/paper/supplementary_material_en.docx outputs/submission/UPLOAD_SET/03_Supplementary/supplementary_material_en.docx
copy outputs/paper/supplementary_material_en.pdf  outputs/submission/UPLOAD_SET/03_Supplementary/supplementary_material_en.pdf
copy outputs/submission/response_to_reviewers.docx outputs/submission/UPLOAD_SET/04_Response/response_to_reviewers.docx
copy outputs/paper/response_to_reviewers.pdf      outputs/submission/UPLOAD_SET/04_Response/response_to_reviewers.pdf
# AUD-08: also refresh the submission-root copy. The 00:42 copy kept the
# superseded "S7; outputs/phase5_ablation.json" sentence after the letter was
# rebuilt, because only the UPLOAD_SET copy was synced here.
copy outputs/paper/response_to_reviewers.pdf      outputs/submission/response_to_reviewers.pdf
copy outputs/submission/cover_letter_revision.docx outputs/submission/UPLOAD_SET/04_Response/cover_letter_revision.docx
copy outputs/paper/cover_letter_revision.pdf      outputs/submission/UPLOAD_SET/04_Response/cover_letter_revision.pdf

echo ""
echo "=== 构建完成 ==="
"$VENV" -X utf8 - \
  outputs/submission/UPLOAD_SET/01_Manuscript/ \
  outputs/submission/UPLOAD_SET/03_Supplementary/ \
  outputs/submission/UPLOAD_SET/04_Response/ <<'PY'
import os, sys, time
for d in sys.argv[1:]:
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name)
        if os.path.isfile(p):
            print(f"{time.strftime('%H:%M', time.localtime(os.path.getmtime(p)))}  "
                  f"{os.path.getsize(p):>10,}  {p}")
PY
