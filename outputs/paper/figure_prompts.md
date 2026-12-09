# Schematic Figure Prompts (writer phase 7_3, v3.0)

BioRender-style prompts for AI image generation of the project's schematic
figures (Figure 1 architecture flowchart). Two model variants are provided —
pick per the author's available tools, iterate, and paste final renders into
`outputs/figures/manual/` for the figure-assembly step.

> Regenerated 2026-10-22 against the current system facts (mingmu-screening
> v2.4, 16 rules / 38 citations, KG 1,867 nodes / 2,342 edges) and the
> mingmu-2 figure palette. The obsolete "expert feedback" loop (retired
> expert panel) and the v2.2 badge were removed.

## 1. Figure 1 — System architecture flowchart

### Variant A — Nano Banana (Gemini image generation)

**Main prompt (English):**

> Create a horizontal scientific workflow flowchart in BioRender style for a clinical decision-support system named "Mingmu", reading left to right in five zones. Zone 1 (input, light-gray box): a "Query" node with a food-and-pill icon, labeled "food / herb + drug + patient factors". Zone 2 (deterministic rule layer, pale-blue boxes with navy #00468B outlines): a "Normalize" node with a database icon labeled "133 × 62 registries, UNKNOWN if absent", then a "Rule engine" node with a checklist icon labeled "16 rules / 38 citations, owns the grade". Zone 3 (retrieval layer, enclosed by a green dashed rounded frame labeled "retrieval", pale-green fills, green #20854E outlines): two parallel nodes — "Evidence store" with a document-stack icon labeled "A×5 > E×1, top-5 chunks", and "Knowledge graph" with a network-graph icon labeled "1,867 nodes / 2,342 edges". Zone 4 (arbitration layer, pale-orange box with orange #E18727 outline): an "LLM arbiter" node with a balanced-scale icon and a small lock badge labeled "±1 grade, escalation floor". Zone 5 (output, light-gray box): a "Report" node with a document icon labeled "rule IDs, evidence, chain". Connect: Query → Normalize → Rule engine with straight gray arrows; Rule engine forks into both retrieval nodes and both merge into the LLM arbiter; arbiter → Report with the edge label "±1". Add a compact legend row of four rounded chips: blue = "rule layer owns the grade", green = "evidence only, never grades", orange = "bounded ±1 review", gray = "input / output". Color semantics for any risk-level swatches: high = #BC3C29, medium = #E18727, low = #20854E, unknown = #BBBBBB. flat vector illustration, BioRender scientific figure style, muted medical palette anchored on navy #00468B, teal #0099B4 and warm neutrals, uniform rounded rectangles, clean sans-serif labels, generous white space, consistent stroke width, no gradients, no shadows, no 3D, no photorealism. All labels in English and spelled exactly as given, large enough to read at double-column width.

**Negative prompt:**

> photorealistic, 3D render, gradient mesh, drop shadows, cluttered layout, tiny illegible text, misspelled labels, watermarks, stock-photo look, cartoonish mascots, rainbow colors, inconsistent icon styles, expert-feedback loop-back arrows

**Suggested parameters:** aspect ratio 16:9 (or 3:2 for double-column);
highest available resolution; "style: flat illustration" if the UI offers it.

### Variant B — image2 (即梦 / Doubao Seedream-style)

**主提示词（中文）：**

> 请用 BioRender 科研插图风格绘制一张横向流程图，展示名为「明目」的临床决策支持系统，从左到右分五个区。第一区（输入，浅灰圆角框）：「Query」节点，配食物与药片图标，标注「food / herb + drug + patient factors」。第二区（确定性规则层，淡蓝底、深蓝 #00468B 描边）：「Normalize」节点配数据库图标，标注「133 × 62 registries, UNKNOWN if absent」；随后「Rule engine」节点配清单图标，标注「16 rules / 38 citations, owns the grade」。第三区（检索层，绿色 #20854E 虚线圆角框，框顶标注「retrieval」，淡绿底）：两个并列节点——「Evidence store」配文献堆图标，标注「A×5 > E×1, top-5 chunks」；「Knowledge graph」配网络图图标，标注「1,867 nodes / 2,342 edges」。第四区（仲裁层，淡橙底、橙 #E18727 描边）：「LLM arbiter」节点配天平图标与小锁徽标，标注「±1 grade, escalation floor」。第五区（输出，浅灰框）：「Report」节点配文档图标，标注「rule IDs, evidence, chain」。连线：Query → Normalize → Rule engine 用灰色直箭头；Rule engine 分叉进入两个检索节点，再汇入 LLM arbiter；arbiter → Report 的箭头标注「±1」。底部加一排四个小圆角色块图例：蓝=「rule layer owns the grade」，绿=「evidence only, never grades」，橙=「bounded ±1 review」，灰=「input / output」。风险等级配色（如出现色块）：高危=#BC3C29、中危=#E18727、低危=#20854E、未知=#BBBBBB。扁平矢量插画、BioRender 科研插图风格、以深蓝 #00468B 与青 #0099B4 为主的柔和医学配色、统一圆角矩形、清晰无衬线标签、留白充分、描边一致；不要渐变、不要阴影、不要 3D、不要照片写实。所有标签使用英文并严格按给定拼写，双栏宽度下清晰可读。

**负面提示词：**

> photorealistic, 3D render, gradient mesh, drop shadows, cluttered layout, tiny illegible text, misspelled labels, watermarks, stock-photo look, cartoonish mascots, rainbow colors, inconsistent icon styles, expert-feedback loop-back arrows

**建议参数：** 画幅 16:9（双栏图可用 3:2）；最高分辨率；风格选「扁平插画」。

## Iteration tips

1. 第一版先确认**布局结构**（左输入 → 中间三层 → 右输出）再调配色。
2. 图中文字若出错，优先在提示词末尾加 "text labels must be spelled
   exactly as given" 或改用矢量工具手动替换文字层。
3. 保持与 Figure 2–5 的配色一致（见 figure contract `color_palette`）。
4. 最终图需导出 PNG ≥600 DPI 或 SVG，供组图使用。

---
Generated for project 「明目」 by build_schematic_prompts.py.
Customize bracketed slots before author submission.
