# 项目级指令：medical agent 搭建

## 输出格式

默认正常回复，该用 Markdown 就用。
仅当用户表示"要复制 / 给我复制 / 给我代码块 / 要拿走 / 手机上看 / 给我个清单"时，
把该部分内容整体放进一个 Markdown 代码块里（围栏内不要 Markdown 语法：
不要 | 表格、不要 ** 加粗；用【标题】分组、缩进表层级、字段写成 "字段: 值"）。
详见全局 ~/.dsh/AGENTS.md。

## 本项目要点（更新于 2026-10-21 投稿前整改后）

- 项目：明目（mingmu）青光眼食物-药物相互作用筛查系统
- 流水线：planner → executor → writer；`state.json` lifecycle_stage: writer，
  in_progress: writer.t7_1_awaiting_author_confirmation（7_1 起全部待作者确认）
- handoff：planner→executor、executor→writer 均 PASS；但门只查存在与非空，查不出内容缺陷
- 稿件：`outputs/paper/manuscript.en.md`（英，7 refs，5 图 5 表）+ `manuscript.md`（中，
  引用编号与参考文献表已对齐），分节在 `outputs/paper/sections/`
- 图：F1 架构 / F2 性能四面板（真实数据）/ F3 demo / F4 轨迹 / F5 失败形态；契约在
  `outputs/figures/contracts/`，渲染用 `scripts/build_figures_local.py`（支持面板级 CSV）
- 已修复（2026-10-21）：A2 泛化落差真数（v2.4 31 例）、B2 校准（0.521→0.036）、
  7_1 假通过、图号漂移、中文引用错位、重复图注、表 5 缺失、SHA 声明、sections 两套文件
- 仍开放（作者动作）：7_1–7_8 逐节确认；7_9 正式开闸；JMIR 官方要求（站点不可达，
  快照标 UNVERIFIED）；作者/ORCID/ICMJE；docx/html 导出为 10-19 旧版需重生成
- 已披露不修：专家面板退役（改盲态跨厂商 LLM 注释者 κ=0.385）、31 例金标 provisional、
  OSF 未注册、LightRAG 索引仍按 v2.2 规则快照构建
- 完整清单：docs/AUDIT_FIX_MASTER.md（唯一清单，.txt 版已废弃）
- 运行前置：中文路径导致 venv GBK 崩溃，python 命令前需 $env:PYTHONUTF8=1
  （详见 docs/DEV_RUNBOOK.md）
