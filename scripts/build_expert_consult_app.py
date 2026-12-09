# -*- coding: utf-8 -*-
"""构建两部分合一的临床医师意见问卷 App（H6 v3，2026-10-19）。

数据源：data/expert_questionnaire_final.json（build_combined_expert_questionnaire.py 产出）
  第一部分（临床建议 20 题）：独立建议 4 选 1 → 对照系统建议 → 认同度 3 选 1 + 备注
  第二部分（病例分级 20 例，开卷）：阅读文献摘要 → 独立判级 4 选 1 + 备注

盲法断言：gold 字段、p2_gold_hidden、layer 标签一律不进 HTML。
产出物 JS 语法 node --check 断言（\\n 转义坑教训：断言最终产物）。
产出：docs/expert_review/expert_consult_app.html + 根目录 临床医师意见问卷_明目.html
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/expert_questionnaire_final.json"


def load_payload() -> dict:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    p1 = [{"id": it["id"], "scenario": it["scenario"], "probe": it["kind"] != "intval",
           "system_level": it["system_level"], "system_advice": it["system_advice"],
           "reason": it.get("reason", ""), "evidence_titles": it.get("evidence_titles", [])}
          for it in data["p1"]["items"]]
    p2 = [{"id": it["case_id"], "title": it["title"], "pair": it.get("pair", ""),
           "kind": it["kind"], "abstract_zh": it["abstract_zh"],
           "pmid": it.get("pmid"), "year": it.get("year")}
          for it in data["p2"]["items"]]
    assert len(p1) == 20 and len(p2) == 12
    return {"p1": p1, "p2": p2,
            "instr_p1": data["p1"]["instruction"], "instr_p2": data["p2"]["instruction"]}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>明目系统 · 临床医师意见问卷</title>
<style>
:root { --ink:#1a2332; --sub:#5a6a7e; --line:#dde4ec; --brand:#166088; --bg:#f4f7fa; --card:#ffffff; --warn:#c0392b; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:"Microsoft YaHei","PingFang SC",sans-serif; background:var(--bg); color:var(--ink); line-height:1.7; }
.wrap { max-width:680px; margin:0 auto; padding:20px 16px 60px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:22px; margin-top:16px; }
h1 { font-size:21px; } h2 { font-size:17px; margin-bottom:10px; }
.sub { color:var(--sub); font-size:14px; }
.meta input, .meta select { width:100%; padding:10px 12px; border:1px solid var(--line); border-radius:8px; font-size:15px; margin-top:4px; }
.meta .row { margin-top:14px; }
.progress { position:sticky; top:0; background:var(--bg); padding:10px 2px; font-size:13px; color:var(--sub); display:flex; justify-content:space-between; z-index:2; }
.bar { height:4px; background:var(--line); border-radius:2px; margin-top:6px; }
.bar i { display:block; height:4px; border-radius:2px; background:var(--brand); transition:width .2s; }
.scenario { font-size:16px; }
.material { background:#f7f9fb; border:1px solid var(--line); border-radius:10px; padding:14px; font-size:14px; max-height:320px; overflow-y:auto; }
.material .t { font-weight:bold; margin-bottom:6px; }
.material .src { color:var(--sub); font-size:12.5px; margin-top:8px; }
.opt { display:block; border:1.5px solid var(--line); border-radius:10px; padding:12px 14px; margin-top:10px; cursor:pointer; font-size:15px; }
.opt:has(input:checked) { border-color:var(--brand); background:#eef5fb; }
.opt input { margin-right:8px; }
.sysbox { border:1px dashed var(--brand); background:#f0f7fc; border-radius:10px; padding:14px; margin-top:14px; font-size:14px; }
.sysbox .lv { font-weight:bold; color:var(--brand); }
.sysbox .ev { color:var(--sub); font-size:12.5px; margin-top:6px; }
button { border:none; border-radius:9px; padding:12px 22px; font-size:15px; cursor:pointer; background:var(--brand); color:#fff; margin-top:18px; font-family:inherit; }
button.ghost { background:#fff; color:var(--brand); border:1.5px solid var(--brand); }
.nav { display:flex; gap:12px; justify-content:space-between; }
textarea { width:100%; border:1px solid var(--line); border-radius:8px; padding:10px; font-size:14px; min-height:56px; margin-top:4px; font-family:inherit; }
.qlabel { font-size:14px; color:var(--sub); margin-top:18px; }
.hidden { display:none; }
.done-actions { display:flex; gap:12px; flex-wrap:wrap; }
.part-tag { display:inline-block; background:var(--brand); color:#fff; border-radius:6px; padding:2px 10px; font-size:12.5px; margin-bottom:8px; }
</style>
</head>
<body>
<div class="wrap">

<section id="pg-intro">
  <div class="card">
    <h1>明目系统 · 临床医师意见问卷</h1>
    <p class="sub" style="margin-top:8px">两部分共 32 题 · 约 20–25 分钟 · 答案无对错之分 · 仅用于研究 · 内容保密</p>
    <p style="margin-top:14px"><b>第一部分（20 题，约 12 分钟）</b>：青光眼患者"饮食/补充剂 × 用药"咨询场景。每题先给出您的建议，随后对照系统建议给出认同度。</p>
    <p style="margin-top:10px"><b>第二部分（12 例，约 10 分钟）</b>：病例分级。<b>A 组（7 例）</b>为文献报道的真实病例（开卷，附摘要）；<b>B 组（5 例）</b>为系统检索范围内暂无病例报告的组合，请按临床经验判断。</p>
    <p class="sub" style="margin-top:10px">支持中断续答：同一台电脑重新打开本文件即可自动继续。</p>
    <div id="resume-banner" class="hidden" style="margin-top:14px;border:1.5px solid var(--brand);border-radius:10px;padding:12px 14px;font-size:14px;background:#eef5fb;">
      检测到本机保存的作答：答题人 <b id="resume-who"></b>，已答 <span id="resume-count"></span> 题。
      <div style="margin-top:8px;display:flex;gap:10px;flex-wrap:wrap;">
        <button id="btn-resume" class="ghost" style="margin-top:0">是本人，继续作答</button>
        <button id="btn-fresh" class="ghost" style="margin-top:0">清空记录，我是新答题人</button>
      </div>
    </div>
    <div class="meta">
      <div class="row"><label>姓名（必填）</label><input id="f-name" placeholder="您的姓名"></div>
      <div class="row"><label>专业方向（选填）</label><select id="f-spec">
        <option value="">请选择</option><option>眼科</option><option>临床药学/药学</option><option>其他临床专业</option></select></div>
      <div class="row"><label>临床/药学工作年限（选填）</label><select id="f-years">
        <option value="">请选择</option><option>5 年以下</option><option>5–10 年</option><option>10 年以上</option></select></div>
    </div>
    <button id="btn-start">开始作答</button>
    <p class="sub" id="start-hint" style="margin-top:8px"></p>
  </div>
</section>

<section id="pg-quiz" class="hidden">
  <div class="progress"><span id="pg-num"></span><span id="pg-role"></span></div>
  <div class="bar"><i id="pg-bar"></i></div>
  <div class="card">
    <span class="part-tag" id="pg-part"></span>
    <div id="q-scenario" class="scenario"></div>
    <div id="q-material-wrap" class="hidden">
      <div class="qlabel">病例材料（开卷）</div>
      <div id="q-material" class="material"></div>
    </div>
    <div id="q-adv-label" class="qlabel"></div>
    <div id="q-options"></div>
    <button id="btn-reveal" class="ghost" style="margin-top:16px">显示系统建议</button>
    <div id="q-sys" class="sysbox hidden"></div>
    <div id="q-agree-wrap" class="hidden">
      <div class="qlabel">对照后，您对系统建议的认同度？</div>
      <div id="q-agree"></div>
    </div>
    <div class="qlabel">备注（选填）</div>
    <textarea id="q-note" placeholder="一句话即可，可跳过"></textarea>
    <div class="nav">
      <button id="btn-prev" class="ghost">上一题</button>
      <button id="btn-next">下一题</button>
    </div>
  </div>
</section>

<section id="pg-done" class="hidden">
  <div class="card">
    <h2>已完成，谢谢！</h2>
    <p style="margin-top:10px">请将答案回传给研究者：</p>
    <div class="done-actions">
      <button id="btn-dl">下载答案文件</button>
      <button id="btn-copy" class="ghost">复制纯文本</button>
      <button id="btn-clear-next" class="ghost">清除本机记录（下一位作答者请点此）</button>
    </div>
    <p class="sub" id="copy-hint" style="margin-top:10px"></p>
  </div>
</section>

</div>
<script>
const D = __PAYLOAD__;
const QUESTIONS = D.p1.map(q => ({part:1, ...q})).concat(D.p2.map(q => ({part:2, ...q})));
const INSTR_P2 = D.instr_p2;
const P1_OPTS = [
  ["A", "建议避免该组合（有明确相互作用风险）"],
  ["B", "可以，但需限量/错时并加强监测"],
  ["C", "无需特别限制"],
  ["D", "不确定（证据不足，建议查证或咨询）"],
];
const P2_OPTS = [
  ["A", "高风险：存在明确的相互作用机制或严重事件报道"],
  ["B", "中风险：建议限量、错时或加强监测"],
  ["C", "低风险：未见有临床意义的相互作用"],
  ["D", "证据不足，难以判断"],
];
const AGREE_OPTS = ["认同", "部分认同（相差一档）", "不认同"];
const KEY = "mingmu_consult_v3";
let expert = {name:"", spec:"", years:""};
let answers = QUESTIONS.map(() => ({choice:null, agree:null, note:"", revealed:false}));
let cur = 0;

function save(){ try { localStorage.setItem(KEY, JSON.stringify({expert, answers, cur})); } catch(e){} }
function load(){ try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.answers && s.answers.length===QUESTIONS.length){ expert=s.expert; answers=s.answers; cur=s.cur||0; return true; } } catch(e){} return false; }
const $ = id => document.getElementById(id);

function answered(i){
  const q = QUESTIONS[i], a = answers[i];
  if (q.part === 1) return a.choice !== null && (!a.revealed || a.agree !== null);
  return a.choice !== null;
}

function render(){
  const q = QUESTIONS[cur], a = answers[cur];
  const nInPart = q.part === 1 ? (cur + 1) : (cur - 19);
  $("pg-num").textContent = "第 " + (cur+1) + " / " + QUESTIONS.length + " 题（本部分第 " + nInPart + " 题）";
  $("pg-role").textContent = expert.name ? ("答题人：" + expert.name) : "";
  $("pg-bar").style.width = (100*cur/QUESTIONS.length) + "%";
  $("pg-part").textContent = q.part === 1 ? "第一部分 · 临床建议" : (q.kind === "literature" ? "第二部分 · A组 文献病例" : "第二部分 · B组 经验判级");
  const opts = q.part === 1 ? P1_OPTS : P2_OPTS;
  if (q.part === 1){
    $("q-material-wrap").classList.add("hidden");
    $("q-scenario").textContent = q.scenario;
    $("q-adv-label").textContent = "您的建议是？";
  } else if (q.kind === "literature") {
    $("q-scenario").textContent = "";
    $("q-material-wrap").classList.remove("hidden");
    $("q-material").innerHTML = '<div class="t">' + q.title + '</div>'
      + (q.pair ? '<div class="src">组合：' + q.pair + '</div>' : '')
      + '<div style="margin-top:6px">' + q.abstract_zh + '</div>'
      + '<div class="src">PMID: ' + (q.pmid || "-") + (q.year ? " · " + q.year : "") + '</div>';
    $("q-adv-label").textContent = "您判断该组合的相互作用风险级别？";
  } else {
    $("q-scenario").textContent = "";
    $("q-material-wrap").classList.remove("hidden");
    $("q-material").innerHTML = '<div class="t">组合：' + q.pair + '</div>'
      + '<div style="margin-top:6px">该组合经系统文献检索暂未发现病例报告（眼科食药交互文献稀缺正是本研究背景）。请按您的临床经验判断其风险级别；不确定请选 D。</div>';
    $("q-adv-label").textContent = "您判断该组合的相互作用风险级别？";
  }
  $("q-options").innerHTML = opts.map(([k,t]) =>
    '<label class="opt"><input type="radio" name="ch" value="' + k + '"' + (a.choice===k?" checked":"") + '>' + k + ') ' + t + '</label>').join("");
  document.querySelectorAll('input[name=ch]').forEach(r => { r.onchange = () => { a.choice = r.value; save(); refresh(); }; });
  const isP1 = q.part === 1;
  $("btn-reveal").classList.toggle("hidden", !isP1 || a.revealed);
  $("q-sys").classList.toggle("hidden", !isP1 || !a.revealed);
  $("q-agree-wrap").classList.toggle("hidden", !isP1 || !a.revealed);
  if (isP1 && a.revealed){
    $("q-sys").innerHTML = '<span class="lv">系统建议：' + q.system_advice + '</span>'
      + (q.reason ? '<div style="margin-top:6px">理由：' + q.reason + '</div>' : "")
      + (q.evidence_titles.length ? '<div class="ev">依据（节选）：' + q.evidence_titles.join("；") + '</div>' : "");
    $("q-agree").innerHTML = AGREE_OPTS.map((t,i) =>
      '<label class="opt"><input type="radio" name="agr" value="' + i + '"' + (a.agree===i?" checked":"") + '>' + t + '</label>').join("");
    document.querySelectorAll('input[name=agr]').forEach(r => { r.onchange = () => { a.agree = +r.value; save(); refresh(); }; });
  }
  $("q-note").value = a.note;
  $("btn-prev").disabled = cur === 0;
  $("btn-next").disabled = false;
  $("btn-next").textContent = cur === QUESTIONS.length-1 ? "完成并导出" : (cur === 19 ? "进入第二部分" : "下一题");
  window.scrollTo(0,0);
}
function refresh(){ render(); }

$("btn-reveal").onclick = () => { answers[cur].revealed = true; save(); render(); };
$("q-note").oninput = () => { answers[cur].note = $("q-note").value.trim(); save(); };
$("btn-prev").onclick = () => { if (cur>0){ cur--; save(); render(); } };
$("btn-next").onclick = () => {
  const a = answers[cur], q = QUESTIONS[cur];
  if (!a.choice){ flashHint("请先选择一个选项"); return; }
  if (q.part === 1 && a.revealed && a.agree === null){ flashHint("请选择对系统建议的认同度"); return; }
  if (cur < QUESTIONS.length-1){
    cur++; save(); render();
  } else {
    $("pg-quiz").classList.add("hidden"); $("pg-done").classList.remove("hidden"); save();
  }
};
function flashHint(msg){ const el = $("btn-next"); el.textContent = msg; setTimeout(() => { render(); }, 1400); }

function resultObj(){
  return { instrument:"mingmu_clinician_v3", expert,
    part1: QUESTIONS.slice(0,20).map((q,i)=>({ qid:q.id, advice:answers[i].choice,
      system_level:q.system_level, agree:["认同","部分认同","不认同"][answers[i].agree] ?? null,
      note:answers[i].note })),
    part2: QUESTIONS.slice(20).map((q,j)=>({ qid:q.id, title_head:q.title.slice(0,40),
      level:answers[j+20].choice, note:answers[j+20].note })),
    exported_at:new Date().toISOString() };
}
$("btn-clear-next").onclick = () => {
  try { localStorage.removeItem(KEY); } catch(e){}
  location.reload();
};
$("btn-dl").onclick = () => {
  const blob = new Blob([JSON.stringify(resultObj(), null, 2)], {type:"application/json"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "明目问卷答案_" + (expert.name||"匿名") + ".json";
  a.click();
};
$("btn-copy").onclick = async () => {
  const r = resultObj();
  const lines = ["【明目问卷答案】答题人:" + r.expert.name + " " + (r.expert.spec||""),
    "— 第一部分 临床建议 —"];
  r.part1.forEach((x,i)=>lines.push((i+1) + ". 建议:" + (x.advice||"-") + " 系统判级:" + x.system_level + " 认同:" + (x.agree??"-") + (x.note?" 备注:"+x.note:"")));
  lines.push("— 第二部分 病例分级 —");
  r.part2.forEach((x,i)=>lines.push((i+1) + ". " + x.title_head + "… 判级:" + (x.level||"-") + (x.note?" 备注:"+x.note:"")));
  try { await navigator.clipboard.writeText(lines.join("\n")); $("copy-hint").textContent = "已复制到剪贴板，可直接粘贴发送"; }
  catch(e){ $("copy-hint").textContent = "复制失败，请改用「下载答案文件」"; }
};

const bindField = id => { const h = () => {
  expert = {name:$("f-name").value.trim(), spec:$("f-spec").value, years:$("f-years").value};
  $("start-hint").textContent = ""; $("start-hint").style.color = "";
  save();
};
const el = $(id); el.oninput = h; el.onchange = h; };
["f-name","f-spec","f-years"].forEach(bindField);

if (load()){
  $("f-name").value = expert.name||""; $("f-spec").value = expert.spec||""; $("f-years").value = expert.years||"";
  // 有作答记录：首页显示横幅，由答题人选择继续或清空重填（一台电脑多位作答者场景）
  const answered = answers.filter(a => a.choice !== null).length;
  if (cur > 0 || answered > 0){
    $("resume-banner").classList.remove("hidden");
    $("resume-who").textContent = expert.name || "（未填姓名）";
    $("resume-count").textContent = answered + "/" + QUESTIONS.length;
  }
}
$("btn-resume").onclick = () => {
  $("pg-intro").classList.add("hidden"); $("pg-quiz").classList.remove("hidden");
  render();
};
$("btn-fresh").onclick = () => {
  try { localStorage.removeItem(KEY); } catch(e){}
  expert = {name:"", spec:"", years:""};
  answers = QUESTIONS.map(() => ({choice:null, agree:null, note:"", revealed:false}));
  cur = 0;
  $("f-name").value = ""; $("f-spec").value = ""; $("f-years").value = "";
  $("resume-banner").classList.add("hidden");
  $("f-name").focus();
};
$("btn-start").onclick = () => {
  expert = {name:$("f-name").value.trim(), spec:$("f-spec").value, years:$("f-years").value};
  if (!expert.name){
    $("start-hint").textContent = "请先填写姓名";
    $("start-hint").style.color = "#c0392b";
    $("f-name").focus();
    return;
  }
  save();
  $("pg-intro").classList.add("hidden"); $("pg-quiz").classList.remove("hidden");
  render();
};
</script>
</body>
</html>
"""


def main() -> int:
    payload = load_payload()
    html = TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))

    # 盲法与措辞断言：gold/层标签不进 HTML；系统用药不得出现"控制眼压"措辞
    assert "gold_risk" not in html and "p2_gold_hidden" not in html, "gold leaked into HTML"
    assert '"kind":"layer1"' not in html and '"kind":"layer3"' not in html and "gold" not in html.split("<script>")[0], "blind leak"
    for d in ("华法林", "达比加群", "利伐沙班", "阿司匹林", "氯吡格雷", "环孢素", "他克莫司"):
        assert f"使用{d}控制眼压" not in html, f"wrong indication wording for {d}"

    targets = [
        ROOT / "docs/expert_review/expert_consult_app.html",
        ROOT / "临床医师意见问卷_明目.html",
    ]
    for t in targets:
        t.write_text(html, encoding="utf-8")
        print(f"written: {t.name} ({len(html)} bytes)")

    # 产出物 JS 语法检查（\n 转义坑曾致整页脚本失效——断言最终产物）
    m = re.search(r"<script>(.*)</script>", html, re.S)
    tmp = ROOT / "_js_syntax_check.tmp.js"
    tmp.write_text(m.group(1), encoding="utf-8")
    try:
        r = subprocess.run(["node", "--check", str(tmp)], capture_output=True, text=True)
        assert r.returncode == 0, f"page JS syntax error: {r.stderr[:400]}"
        print("JS syntax check: PASS (node --check)")
    except FileNotFoundError:
        print("WARNING: node not found, skipped JS syntax check")
    finally:
        tmp.unlink(missing_ok=True)

    n_lit = sum(1 for x in payload["p2"] if x.get("kind") == "literature")
    n_zh = sum(1 for x in payload["p2"] if x.get("kind") == "literature" and x["abstract_zh"])
    print(f"P1: {len(payload['p1'])} 题（建议→对照→认同）| P2: {len(payload['p2'])} 例"
          f"（A组文献 {n_lit}，中文摘要 {n_zh}/{n_lit}；B组经验判级 {len(payload['p2'])-n_lit}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
