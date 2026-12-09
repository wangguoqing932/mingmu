# 数据事故记录：僵尸进程覆写 baseline_predictions.jsonl（2026-10-09）

## 事件

上一会话遗留的后台任务 `exec_c9248cbe`（旧版 v1 评估脚本"Phase 5 全量计分（P0 修复后正式跑）"）
在会话切换后持续运行数小时，于今日完成时将其内存中的 10,840 条**旧 schema**预测
（`inscope5` 数据集命名、无 `entity_a`/`question`/层级链字段、naive_rag 未修复版本）
一次性覆写至 `outputs/baseline_predictions.jsonl`，与当时正在进行的 v2.2 full_system
重跑追加产生交错污染（文件达 11,103 行，新旧混合）。

同批被覆写的还有 `outputs/phase5_metrics.json`（被旧版 accuracy 语义格式覆盖）。

## 发现

figure2 生成时 `KeyError: 'inscope5'` 暴露数据集命名异常 → 反查预测文件发现
`inscope5`×160 行 + 无 entity_a 字段行 → 任务通知时间线与旧任务日志
（`[OVERALL] FULL PASS` 为 v1 脚本独有签名）交叉确证。

## 处置

1. 立即停止 v2.2 重跑（exec_a83b89d6，已写 263 条，弃置）
2. 从 `baseline_predictions_v21_backup.jsonl`（17:22 完好快照，含修复后 naive_rag）恢复
3. 剥离 full_system 行（8,130 条基线保留，schema/命名校验通过）
4. 在干净基底上重启 v2.2 重跑（exec_f2a31248）
5. `phase5_metrics.json` 由重跑收尾块以 layer-aware 格式重新生成

## 影响与遗留

- **丢失**：v2.2 重跑前 263 条进度（约 15 分钟，已重跑）
- **无损**：v2.1 全部基线数据（两份备份链：run1_backup → v21_backup）
- **未受影响**：六表/FN 表/crosscut/F4 判定（旧任务不写这些路径；且其完成时间晚于最后一次生成，
  生成所读文件为当时完好的 v2.1 数据——生成产物与 v2.1 数据一致，将在 v2.2 重跑后全部重新生成）

## 防再发

后续长任务一律：输出文件带运行标识或先 `flock`；会话结束前检查无在途写盘任务。
本次事故根因是**跨会话僵尸进程**，脚本层面无缺陷；评估脚本本身的增量写+断点续跑设计
在本次恢复中发挥了预期作用。
