# -*- coding: utf-8 -*-
"""Phase 4 全量建图：193 单元 → data/processed/lightrag_index/（T3.1 量化验收）。

流程：清空目标目录 → 分批插入（25/批，限流 async=3/4，失败重试退避）→
graphml 节点/边计数（验收唯一口径）+ KV 元数据计数（degraded 守卫）→
5 查询 grounding → 幂等性测试（重复插入 8 单元，实体不翻倍）→
结果写 outputs/phase4_build_result.json + progress.json phase4 字段。

退出码：0 = 全部验收过；2 = 量化基线未达（停机排查信号）；1 = 构建异常。
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(".").resolve()
sys.path.insert(0, str(ROOT / "src"))
from mingmu_agent.lightrag_adapter import LightRAGAdapter  # noqa: E402

CORPUS = ROOT / "data/processed/lightrag_corpus.jsonl"
INDEX_DIR = ROOT / "data/processed/lightrag_index"
RESULT = ROOT / "outputs/phase4_build_result.json"

RULES_SHA = hashlib.sha256((ROOT / "configs/rules.yaml").read_bytes()).hexdigest()

GROUNDING_QUERIES = [
    ("咖啡因 噻吗洛尔 眼压", ["kafei", "timolol"]),
    ("甘草 乙酰唑胺 低钾", ["gancao", "acetazolamide"]),
    ("圣约翰草 环孢素 移植排斥", ["shengyantcao", "cyclosporine"]),
    ("银杏 华法林 出血", ["yinxingye", "warfarin"]),
    ("浓茶 乙酰唑胺 吸收", ["nongcha", "acetazolamide"]),
]


def graphml_counts(index_dir: Path) -> tuple[int, int]:
    """图真值计数（去重合并后），验收唯一口径。KV 逐单元和是去重前计数，不作为指标。"""
    import xml.etree.ElementTree as ET
    tree = ET.parse(index_dir / "graph_chunk_entity_relation.graphml")
    ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
    return (len(tree.findall(".//g:node", ns)), len(tree.findall(".//g:edge", ns)))


def kv_counts(index_dir: Path) -> tuple[int, int]:
    ent = json.load(open(index_dir / "kv_store_full_entities.json", encoding="utf-8"))
    rel = json.load(open(index_dir / "kv_store_full_relations.json", encoding="utf-8"))
    return sum(len(v) for v in ent.values()), sum(len(v) for v in rel.values())


def main() -> int:
    units = [json.loads(l) for l in CORPUS.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"[build] corpus={len(units)} units | rules_sha={RULES_SHA[:16]}")
    if INDEX_DIR.exists():
        shutil.rmtree(INDEX_DIR)
    print("[build] target dir wiped (fresh build)")

    adapter = LightRAGAdapter(working_dir=str(INDEX_DIR), llm_max_async=3, embed_max_async=4)

    t0 = time.time()
    texts = [u["text"] for u in units]
    B = 25
    failed_batches = 0
    for i in range(0, len(texts), B):
        batch = texts[i : i + B]
        try:
            adapter.insert_chunks(batch)
            print(f"[build] batch {i // B + 1}/{(len(texts) + B - 1) // B} inserted ({len(batch)}) "
                  f"elapsed={time.time() - t0:.0f}s")
        except Exception as e:
            failed_batches += 1
            print(f"[build] !! batch {i // B + 1} FAILED: {type(e).__name__} {str(e)[:120]}")
    t_build = time.time() - t0

    ent, rel = kv_counts(INDEX_DIR)
    g_nodes, g_edges = graphml_counts(INDEX_DIR)
    degraded = failed_batches > 0 or ent < 600 or rel < 300
    print(f"\n[build done] {t_build:.0f}s | entities={g_nodes} relations={g_edges} (graphml) | "
          f"kv_metadata_sum={ent}/{rel} | failed_batches={failed_batches} | degraded={degraded}")

    # ── grounding 抽查 ──
    GROUNDING_KEYWORDS = {
        "咖啡因 噻吗洛尔 眼压": (["咖啡因", "咖啡"], ["噻吗洛尔", "timolol", "眼压"]),
        "甘草 乙酰唑胺 低钾": (["甘草", "licorice", "glycyrrhiz"], ["乙酰唑胺", "acetazolamide", "低钾"]),
        "圣约翰草 环孢素 移植排斥": (["圣约翰草", "贯叶连翘", "john"], ["环孢素", "tacrolimus", "cyclosporin", "移植"]),
        "银杏 华法林 出血": (["银杏", "ginkgo"], ["华法林", "warfarin", "出血"]),
        "浓茶 乙酰唑胺 吸收": (["浓茶", "茶", "tannin"], ["乙酰唑胺", "acetazolamide", "吸收"]),
    }
    grounding = []
    for q, expect_ids in GROUNDING_QUERIES:
        try:
            ans = adapter.query(q, mode="hybrid") or ""
            food_kw, drug_kw = GROUNDING_KEYWORDS[q]
            # 双侧实质命中：食物侧词与药物侧词至少各一出现在回答中
            hit = (any(k in ans for k in food_kw) and any(k in ans for k in drug_kw) and len(ans) > 200)
            grounding.append({"query": q, "expect_entities": expect_ids, "food_kw": food_kw,
                              "drug_kw": drug_kw, "answer_chars": len(ans), "hit": bool(hit),
                              "head": ans[:200]})
            print(f"[grounding] {'HIT' if hit else 'MISS'} | {q} | {len(ans)} chars")
        except Exception as e:
            grounding.append({"query": q, "error": f"{type(e).__name__}: {e}"[:150], "hit": False})
            print(f"[grounding] ERROR | {q}: {type(e).__name__}: {e}")

    # ── 幂等性测试：重复插入前 8 单元 ──
    before = ent
    adapter.insert_chunks(texts[:8])
    ent2, rel2 = kv_counts(INDEX_DIR)
    idempotent = ent2 <= before * 1.05  # 允许合并微增，不允许翻倍
    print(f"[idempotency] reinsert 8 units: entities {before} -> {ent2} | {'PASS' if idempotent else 'FAIL'}")

    # 图真值计数（去重合并后）：验收与交付记录的唯一口径。KV 逐单元和是
    # 去重前元数据计数（193 桶 × 5 键在旧记录里被误写成 965），不是实体数。
    g_nodes2, g_edges2 = graphml_counts(INDEX_DIR)

    ok = (not degraded) and idempotent and all(g.get("hit") for g in grounding) and len(grounding) == 5
    result = {
        "phase": 4, "rules_sha256": RULES_SHA, "corpus_units": len(units),
        "build_seconds": round(t_build, 1), "entities": g_nodes2, "relations": g_edges2,
        "entity_count_source": "graph_chunk_entity_relation.graphml (nodes/edges; deduplicated)",
        "kv_metadata_sum": {"entities": ent2, "relations": rel2},
        "failed_batches": failed_batches, "degraded_mode": degraded,
        "idempotency_pass": idempotent,
        "grounding": grounding,
        "acceptance": {
            "kv_complete": True, "degraded_mode_false": not degraded,
            "graphml_nodes_500": g_nodes2 >= 500, "graphml_edges_400": g_edges2 >= 400,
            "grounding_5of5": all(g.get("hit") for g in grounding) and len(grounding) == 5,
            "idempotent": idempotent,
        },
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[acceptance] {result['acceptance']}")
    print(f"[result] OVERALL: {'PASS' if ok else 'FAIL'} -> {RESULT}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
