# 开发运行手册（环境纪律）

## Python 环境
- 解释器：`.venv\Scripts\python.exe`（3.10.4）
- **所有命令前设 `PYTHONUTF8=1`**（中文项目路径 + .pth 编码；缺省会在部分子进程触发 UnicodeDecodeError）
- venv 位于含中文路径下（`D:\Desktop\medical agent搭建\.venv`）——目前可用但属风险项；
  若再现编码崩溃，迁移方案：`python -m venv C:envs\mingmu` + 重装依赖（pyproject.toml 全量声明）

## 冻土纪律
- `configs/rules.yaml` SHA 7d4e9406 冻结。**任何字节级改动（含注释）= 索引失配 = Phase 4 重建链（小时级+LLM 成本）**
- 已知文档漂移：rules.yaml L1 注释写"13 条"，实际 15 条（13 活跃+2 扩展）——**不改文件**，
  以本文档与 rule_list.csv（generate_tables 产出）为准；待 Phase 6 目录扩展触发重建时一并修正

## 状态机
- 阶段完成必须走 skill 的 update_state.py（自定义脚本跑完要补登记——Phase 5 教训）
- 会话切换前清点在途写盘后台任务（数据事故 2026-10-09 教训，见 outputs/DATA_INCIDENT_2026-10-09.md）

## 提交前硬性检查（审计五轮沉淀）

1. **新增/修改的脚本必须在当前平台真跑一次**——"修好了但没真正运行过"已发生三次
   （r3 扰动 v2 没落盘 / r4 checker 没跑 / r5 日志与 JSON 不一致）；运行输出摘要贴进 commit message。
2. **禁用 heredoc 写含 `
` 的代码补丁**（转义三次咬人）——改用编辑工具或整文件重写。
3. **禁止依赖 shell 外部命令的 Python 脚本**（Windows 无 grep/flock）——用 pathlib/原生实现，
   或 `shutil.which` 探测 + 降级路径。
4. 会话切换前清点在途写盘后台任务；长任务输出文件带运行标识。

## v2.2 计分复现口径（2026-10-09 追加）

LLM 主通道已于 v2.2 冻结后切换智谱 GLM（Command Code 网关失效）。**重算 Phase 5 冻结数字
必须用 DeepSeek-v4.1-flash 仲裁配置**（v2.2 口径：`.env` 恢复 DEEPSEEK_* 三键后重跑）；
当前 `.env` 默认 GLM 通道，直接重跑得到的是新配置数字，**不构成 v2.2 复现**。
基线 8130 行（v2.1）与 full_system 2710 行（v2.2）的来源见 `outputs/phase5_provenance.json`。
