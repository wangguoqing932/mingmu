import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

d = json.load(open("outputs/paper/citation_pool.json", encoding="utf-8"))
ids = [e["pool_id"] for e in d["entries"]]
print("pool_id 列表:", ids)
print()

# 正文用到的标记
used = set()
for f in ["outputs/paper/introduction.md", "outputs/paper/methods.md",
          "outputs/paper/results.md", "outputs/paper/discussion.md"]:
    t = open(f, encoding="utf-8").read()
    for m in re.findall(r"\[(POOL-[^\]\[]+)\]", t):
        for part in m.split(","):
            used.add(part.strip())
print("正文实际引用的 pool_id:", sorted(used))
print()
missing = sorted(u for u in used if u not in ids)
unused = sorted(i for i in ids if i not in used)
print("正文引用了但池中没有的:", missing if missing else "无")
print("池中有但正文未用的  :", unused if unused else "无")
print()

print("=== 池条目的 section 标注 ===")
for e in d["entries"]:
    print(f"  {e['pool_id']:22s} section={e.get('section')}  is_retracted={e.get('is_retracted')}")

print()
print("=== Introduction 引用覆盖度逐段检查 ===")
t = open("outputs/paper/introduction.md", encoding="utf-8").read()
paras = [p for p in t.split("\n\n") if len(p.strip()) > 120 and not p.strip().startswith("#") and not p.strip().startswith(">")]
for i, p in enumerate(paras, 1):
    n = len(re.findall(r"\[POOL-[^\]]+\]", p))
    head = " ".join(p.split())[:65]
    print(f"  第{i}段: 引用标记 {n} 个 | {head}...")

print()
print("=== 强声明是否有引用支撑 ===")
strong = {
    "systematic search found no prior": "新颖性声明",
    "first ophthalmology-specialized": "首创性声明",
    "no prior food": "无先例声明",
}
for k, label in strong.items():
    for m in re.finditer(re.escape(k), t, re.I):
        s = max(0, m.start() - 100)
        seg = t[s:m.start() + 220]
        has = "POOL-" in seg
        print(f"  [{label}] 附近有引用标记: {has}")
        print(f"      ...{' '.join(seg.split())[:170]}...")
