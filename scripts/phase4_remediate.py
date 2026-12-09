# -*- coding: utf-8 -*-
"""Phase 4 修复 v2（审查 P1 三项）：
① 零实体 doc 定向重抽：adelete → 语料原文+缓存变异后缀重插（绕开坏缓存重放）；
   每轮后用 FRESH adapter 会话（避开 pipeline-status 未初始化），最多 2 轮；
② 每轮报 graphml 真值；③ 输出残留清单。

用法: python scripts/phase4_remediate.py [--rounds N]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(".").resolve()
sys.path.insert(0, str(ROOT / "src"))
from mingmu_agent.lightrag_adapter import LightRAGAdapter  # noqa: E402

IDX = ROOT / "data/processed/lightrag_index"
CORPUS = ROOT / "data/processed/lightrag_corpus.jsonl"
MUTATION = "\n[重新评估记录]"  # 语义中性缓存变异后缀


def kv():
    docs = json.load(open(IDX / "kv_store_full_docs.json", encoding="utf-8"))
    ents = json.load(open(IDX / "kv_store_full_entities.json", encoding="utf-8"))
    chunks = json.load(open(IDX / "kv_store_text_chunks.json", encoding="utf-8"))
    return docs, ents, chunks


def doc_entity_counts(docs, ents, chunks):
    chunk2doc = {}
    for cid, rec in chunks.items():
        fid = rec.get("full_doc_id") or (rec.get("attributes", {}) or {}).get("full_doc_id")
        if fid:
            chunk2doc[cid] = fid
    counts = {did: 0 for did in docs}
    for _eid, ent in ents.items():
        for sid in str(ent.get("source_id", "")).split(";"):
            fid = chunk2doc.get(sid.strip(), "")
            if fid:
                counts[fid] = counts.get(fid, 0) + 1
    return counts


def graphml_counts():
    import xml.etree.ElementTree as ET
    tree = ET.parse(IDX / "graph_chunk_entity_relation.graphml")
    ns = {"g": "http://graphml.graphdrawing.org/xmlns"}
    return len(tree.findall(".//g:node", ns)), len(tree.findall(".//g:edge", ns))


def main(rounds: int = 2) -> int:
    corpus = {}
    for l in CORPUS.read_text(encoding="utf-8").splitlines():
        if l.strip():
            u = json.loads(l)
            corpus[u["text"]] = u

    for round_no in range(1, rounds + 1):
        # FRESH adapter 每轮新会话（pipeline 状态干净）
        adapter = LightRAGAdapter(working_dir=str(IDX.resolve()), llm_max_async=2, embed_max_async=4)
        docs, ents, chunks = kv()
        counts = doc_entity_counts(docs, ents, chunks)
        zero = [did for did, n in counts.items() if n == 0]
        print(f"[round {round_no}] docs={len(docs)} zero-entity={len(zero)}")
        if not zero:
            break
        fixed = 0
        for did in zero:
            rec = docs.get(did, {})
            content = rec.get("content", "") if isinstance(rec, dict) else str(rec)
            unit = corpus.get(content)
            if unit is None:
                for text, u in corpus.items():
                    if text[:60] and text[:60] in content[:400]:
                        unit = u
                        break
            if unit is None:
                print(f"  [skip] {did[:18]} 非语料单元")
                continue
            print(f"  [re-extract] {unit['insert_id'][:36]}")
            try:
                adapter._run(adapter.rag.adelete_by_doc_id(did))
                time.sleep(0.2)
                # 缓存变异：追加语义中性后缀改变 prompt 哈希 → 强制新抽取
                adapter.insert_chunks([unit["text"] + MUTATION])
                fixed += 1
            except Exception as e:
                print(f"    !! {type(e).__name__}: {str(e)[:90]}")
            time.sleep(0.3)
        print(f"  [round {round_no}] re-extracted {fixed}/{len(zero)}")
        adapter = None  # 释放会话

    # 终态
    adapter = LightRAGAdapter(working_dir=str(IDX.resolve()), llm_max_async=2, embed_max_async=4)
    docs, ents, chunks = kv()
    counts = doc_entity_counts(docs, ents, chunks)
    zero = [did for did, n in counts.items() if n == 0]
    nodes, edges = graphml_counts()
    print(f"\n[final] zero-entity docs={len(zero)} | graphml nodes={nodes} edges={edges}")
    for did in zero[:10]:
        rec = docs.get(did, {})
        content = (rec.get("content", "") if isinstance(rec, dict) else str(rec))[:80]
        print(f"  residual: {did[:18]} | {content}")
    return 0 if not zero else 1


if __name__ == "__main__":
    import sys
    sys.exit(main(int(sys.argv[sys.argv.index("--rounds") + 1]) if "--rounds" in sys.argv else 2))
