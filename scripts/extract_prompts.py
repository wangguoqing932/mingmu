"""Extract the arbiter prompts from the shipped source, verbatim.

Reviewer 2 (point 7) asks for the evaluated prompts. This writes them from
src/mingmu_agent/safety_agent.py rather than restating them, so the package
cannot drift from the code that ran.
"""
import ast
import re
from pathlib import Path

SRC = Path("src/mingmu_agent/safety_agent.py")
text = SRC.read_text(encoding="utf-8")

# --- system prompt: a parenthesised concatenation of literals -----------------
m = re.search(r"_ARBITER_SYSTEM\s*=\s*\((.*?)\n\)\n", text, re.S)
assert m, "_ARBITER_SYSTEM not found"
block = m.group(1)

# Use the Python parser on a synthetic expression so escapes resolve exactly.
try:
    pieces = ast.literal_eval("(" + block + ")")
    system_prompt = pieces
except Exception:
    system_prompt = "".join(ast.literal_eval(lit) for lit in re.findall(r'"(?:[^"\\\\]|\\\\.)*"', block))

Path("reviewer_package/prompts/arbiter_system.txt").write_text(system_prompt, encoding="utf-8")
print("[system prompt]", len(system_prompt), "chars")
print(system_prompt)
print()

# --- user prompt: the f-string template, reproduced verbatim ------------------
m2 = re.search(r"def _arbiter_user_prompt\((?:.|\n)*?\n    \)\n", text)
assert m2, "_arbiter_user_prompt not found"
header = (
    "# Extracted verbatim from src/mingmu_agent/safety_agent.py::_arbiter_user_prompt\n"
    "# This is the exact Python f-string template that builds the arbiter's user message.\n"
    "# Placeholders resolve at call time from the entity records, the rule signals and the\n"
    "# retrieved evidence context.\n\n"
)
Path("reviewer_package/prompts/arbiter_user_template.txt").write_text(
    header + m2.group(0), encoding="utf-8"
)
print("[user template]", len(m2.group(0)), "chars")

# --- annotator prompt (the blinded second LLM of Methods 2.7) -----------------
ann = Path("scripts/run_llm_annotator_agreement.py")
if ann.exists():
    t = ann.read_text(encoding="utf-8")
    m3 = re.search(r"ann_system\s*=\s*\((.*?)\n    \)", t, re.S)
    assert m3, "annotator system prompt not found"
    ann_system = ast.literal_eval("(" + m3.group(1) + ")")
    Path("reviewer_package/prompts/annotator_system.txt").write_text(ann_system, encoding="utf-8")
    m4 = re.search(r'prompt\s*=\s*(f?"Case abstract:.*?")', t)
    assert m4, "annotator user template not found"
    header = (
        "# Extracted verbatim from scripts/run_llm_annotator_agreement.py\n"
        "# The f-string builds the annotator's user message; {abstract} resolves at call time.\n\n"
    )
    Path("reviewer_package/prompts/annotator_user_template.txt").write_text(
        header + m4.group(1) + "\n", encoding="utf-8"
    )
    print("[annotator] wrote system + user template")
else:
    print("[annotator] run_llm_annotator_agreement.py not found")
