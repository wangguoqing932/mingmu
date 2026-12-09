# SUBMISSION_STATUS.md — 明目 → Frontiers in Pharmacology

**状态（2026-10-23 凌晨，真机 Edge 第二轮后）：草稿 10922879 已在 176 账号下绑定并打开，期刊/类型/Scope/主稿已核验正确；5 张图全部在服务器但 DisplaySequence 错位（显示序 1-5 = 图 2/3/5/1/4，应为 1/2/3/4/5）——需删 5 张按序重传（每次 fresh reload 一张，注入+Save 通路已验证）；之后 Running title/Methods 重填、Authors 卡 2、Editorial/Statements/Payment、Submit。未提交。**

**投稿账号**：17690924120@163.com（Loop = Wang Guoqing，一作；卡 1 邮箱锁定）
**通讯作者应设**：Xianglong Yi（yixianglong1010@163.com）

## 真机 Edge 续投要点（本轮实证）

> **2026-10-23 真机会话结束时状态**：Edge 已登录 176 账号（Wang Guoqing），草稿 10922879 已绑定打开，页面停在 Submission details 节。**未做任何删除/改动**。图序错位待修（见下），续投请直接从该页面开始或刷新后开始。

## 真机 Edge 续投要点（本轮实证）

- 真机 Edge 已登录 **17690924120@163.com（Wang Guoqing）**；旧账号 yixianglong1010 已登出
- 续投 URL：`https://www.frontiersin.org/submission/submit?status=p&id=10922879` → 直接绑定（无弹窗时正常）
- 服务端最新状态（getallfiles API 实测）：
  - FIGUR 5 张全在，但 **DisplaySequenceNumber 错位**：显示序 1=Figure2_performance、2=Figure3_arbiter、3=Figure5_failure_modes、4=Figure1_architecture、5=Figure4_evaluation_design（应为 1=architecture、2=performance、3=arbiter、4=evaluation、5=failure）
  - 修复法：在投稿页 Figures 区逐行点 🗑 删除 5 张（真机 UI 删除按钮可用），然后**按图 1→5 顺序重传**（服务端取最小空缺 seq，顺序即位次）；文件在 `outputs/submission/frontiers_upload/figure{1-5}_*.tiff`（600dpi LZW，isFileCorrupted 实测可通过）
  - MNSCR：Manuscript.DOCX + Manuscript.PDF ✅（切 section 后需复查是否仍在）
  - SUPPL：supplementary_materials.docx ✅（服务端名 Table 1.DOCX）⚠️ 多 2 条残留待删（Editorial 1.DOCX、Table 2.DOCX）
  - RELAT：空 ❌ cover_letter.docx 未传
- 传文件通路（真机）：投稿页 Figures 槽 Browse files 会打开系统文件对话框——computer-use 可直接键入完整路径+Enter；或用注入法（每个文件操作前 **reload 页面**保健康窗口）
- 重传后必点 #mySubmissionSave → `getallfiles/{id}/{MNSCR|FIGUR|SUPPL|RELAT}` 验证

## 〇乙、剩余人工/自动化步骤（按序）

1. **删 5 张错序图**（Figures 区每行 🗑）→ 按 1→5 重传 → Save → getallfiles 验证 DisplaySequence 1-5 = architecture/performance/arbiter/evaluation/failure
2. **Manuscript information** 节：Running title（"Mingmu rule-based FDI screening"）+ Methods（3800 字符纯文本，`_form_fields.json` 有现成内容）重填 → Save（换 section 后需复查是否丢失）
3. **Authors** 节：Add another author → yixianglong1010@163.com / Xianglong Yi → 单位同卡 1 → **通讯勾选移到卡 2** → 电话 China+86 → CRediT（GW=Conceptualization/Methodology/Software/Validation/Formal analysis/Investigation/Data curation/Writing–original draft/Visualization；XY=Conceptualization/Supervision/Writing–review & editing）→ Save
4. **Editorial** → Save
5. **Statements**：4 单选（无 COI/未一稿多投/无资助）+ AI 说明（LLM 用作系统组件与盲态注释者，见稿 §2.4/§2.7）+ 三份问卷（口径：无患者数据、匿名三医师调查非人体研究、无需伦理批准）→ Save
6. **Payment**：同意 APC（3,150 CHF 录用后付）+ China → Save
7. **Submit** → 成功页 → My Frontiers → Go to manuscript 记 **Article ID** → 回写本文件

## 一、预警名单检查（铁律 1）

- 查询 "Frontiers in Pharmacology" 与 ISSN 1663-9812：**未命中**中科院预警名单（2020–2026 全部年度，2026-10-22 查询）。非禁投。

## 二、投稿前检查（已全部通过）

- 口径重构核验：作者 2026-10-22 18:26 改稿（31 例拆分 7 例文献病例 + 24 例注册表范围对）与数据独立复算全部吻合：7/7 多数决、32/35 seed 级、高危 6/6、24 对系统 23/24、规则层 24/24、105/120；基线 graph 6/7、direct LLM 4/7、keyword 0/7、rules 5/7。
- 摘要 **336 词**（Frontiers 350 词限内）；章节名已改 "Materials and methods"（Frontiers 式）。
- ORCID 双号校验合法（check_orcid.py）。
- 稿件声明节齐全（Ethics/Data availability/Author contributions(CRediT)/Funding/COI/Generative AI statement）。
- 图：5 张 300dpi JPG（16.1–19.5cm 宽）与 600dpi LZW TIFF 备于 `outputs/submission/frontiers_upload/`。

## 三、系统内状态（Submission ID **10922879**，服务端 API 实测）

续投入口：`https://www.frontiersin.org/submission/submit?status=p&id=10922879`（打开后若有对话框点 **Continue**）

| 项 | 服务端真值 | 状态 |
|---|---|---|
| JournalId | 184 = Frontiers in Pharmacology | ✅ 已落库 |
| SpecialtyId | 401 = Ethnopharmacology | ⚠️ 已落库但**建议换**（见下） |
| ArticleTypeId | 0（被重置） | ❌ 需重选 Original Research |
| Title | "Mingmu: rule-based food–drug interaction screening in glaucoma" | ✅ |
| Abstract | 2182 字符（336 词） | ✅ |
| Keywords | 7 个（系统自动提取+手动混合，均相关） | ✅ |
| Running title / Methods | 未落库（页面值在、Save 未生效） | ❌ 需重填重存 |
| 文件 MNSCR | Manuscript.DOCX(34KB) + Manuscript.PDF(327KB)，IsUploaded=true | ✅ |
| 文件 FIGUR | Figure 1–3.TIFF ✅；**Figure 4.TIFF(621.43KB)=图 1 的重复内容** ❌；图 5 ❌ | ⚠️ |
| 文件 SUPPL / RELAT | 空（缺 supplementary_materials.docx / cover_letter.docx） | ❌ |
| Authors / Editorial / Statements / Payment | 未开始 | ❌ |
| APC 预估 | **3,150.00 CHF，Payment after acceptance**（系统底栏实测） | 记账 |

## 四、⚠️ 重要决策待作者确认：specialty section

选了 Ethnopharmacology 后，Article type 下拉**只有 3 项（无 Original Research）**——该 section 不收本稿类型。期刊自述"传统医学取向投稿应去 Ethnopharmacology"，但本稿体裁是 CDS 系统工程+安全评估。**建议换 Drugs Outcomes Research and Policies**（同刊、10-17 轮同型稿件 OphDDI 投过、确认有 Original Research）。换法：Journal1 卡片重选期刊 → 同刊 → specialty 列表选 Drugs Outcomes Research and Policies → Select → Save。

## 五、卡点与教训（技术交底）

> **2026-10-22 深夜补充**：文件上传注入通路确认为**平台侧不可复现防御**——同一最小序列（干净 reload→注入→Save）对 Figure 1-4 成功、对 Figure 5 反复失败；hook XHR 会直接破坏组件。剩余 4 个文件（正确图 4、图 5、supplementary、cover letter）在**真人浏览器里上传是普通操作**（拖/选文件即可），自动化不应再循环注入。
1. **Frontiers 门户 Angular 页面状态极易损坏**：期刊卡/文件列表渲染丢失、morphsearch disabled、XHR 校验静默失败反复出现。reload+重开标签页只能部分恢复。
2. 文件上传成功通路 = 节展开后 `input[type=file]` 注入（DataTransfer + change）→ **必须点该节 Save** 才落库；但通路**时灵时不灵**（同序列成功/失败均出现过，页面存活时长相关）。服务端文件名会被规范化（Figure 1.TIFF / Manuscript.DOCX），验证须用 `fileuploads/getallfiles/{submissionId}/{MNSCR|FIGUR|SUPPL|RELAT}`，不要信 UI 列表。
3. **Figure 4 槽是图 1 的重复**（621.43KB 与 Figure 1 完全相等）；删除通道全部被封（DELETE 方法被环境拦、undofile 404、UI 列表不渲染无法点 remove）。修复路径＝UI 每行的 Replace（需要文件列表渲染恢复）或重传同槽。
4. 会话超长后页面 evaluate 会持续超时（主线程挂死），需关闭标签页重开。
5. **isFileCorrupted 校验**：POST FormData(file) 至 `/fileuploads/isFileCorrupted/{ContentType}`；校验器对部分文件返回 true 即放弃上传（不报错、UI 卡 Uploading）。此前 LZW TIFF 已有成功落库先例（Figure 1-3.TIFF），格式不是死结。

## 六、剩余步骤清单（续投时按序）

1. 打开续投 URL → 点 Continue 绑定草稿
2. Journal1 卡：移除 → morphsearch 键入 Pharmacology（真实键入+空格/退格触发过滤）→ Frontiers in Pharmacology → specialty 选 **Drugs Outcomes Research and Policies** → Select → **Save**（#mySubmissionSave）
3. Article type = Original Research（#article-type 下拉）→ Save
4. 重填 Running title（"Mingmu rule-based FDI screening"）与 Methods（纯文本，去 markdown 符号）→ Save（#myArticleSave）
5. 文件（每传一个 → Save → `getallfiles` 验证）：替换 Figure 4（正确图 4）→ Figure 5 → SUPPL: supplementary_materials.docx → Review only: cover_letter.docx
6. Authors：卡 1 = 账号本人（Wang Guoqing，邮箱锁 17690924120@163.com）→ Add author Yi Xianglong（yixianglong1010@163.com，通讯勾选，电话国家码 China +86）→ CRediT（GW: conceptualization/methodology/software/validation/formal analysis/investigation/data curation/writing-original draft/visualization；XY: conceptualization/supervision/writing-review & editing）→ **先 Save 再排序**
7. Editorial：直接 Save（推荐审稿人选填）
8. Statements：4 单选 + 3 问卷（伦理口径=稿件 §Ethics statement：无患者数据、匿名医师调查非人体研究、无需伦理批准）+ AI 说明框（真实键入+失焦）
9. Payment：同意 APC（3,150 CHF 录用后付）+ 国家码 China → Save
10. `validations/get/10922879` Errors 必须为空 → Preview → **Submit** → 成功页 → My Frontiers → Go to manuscript 记 **Article ID**（≠10922879）
11. 回写本文件 + 关联本地 writer 门（7_9 confirm 需投稿完成后）

## 七、本地产物位置

- 投稿主稿：`outputs/submission/manuscript_en.docx`（含作者页）+ `frontiers_upload/manuscript_en.pdf`（LibreOffice 转，20 页文本完整）
- 图：`frontiers_upload/jpg/Figure{1-5}_mingmu.jpg`（300dpi）与 `frontiers_upload/figure{1-5}_*.tiff`（600dpi LZW）
- Cover letter / Supplementary：`frontiers_upload/cover_letter.docx`、`supplementary_materials.docx`
- 表单数据包：`frontiers_upload/_form_fields.json`
