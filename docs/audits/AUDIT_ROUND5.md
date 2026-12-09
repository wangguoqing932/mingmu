明目项目 第五轮审核报告
日期：2026-10-09
审核范围：提交 c9c6775 / daacc80 / 4699089（audit-r3/r4/r5）
方法：逐项回到文件核对实质内容，不采信提交信息与自述

════════════════════════════════════════
一、本轮修复验证：4 条建议 3 条落实
════════════════════════════════════════

□ 建议2 内容完整性检查器 —— 已创建（但有致命缺陷，见第二节）
  文件：scripts/check_content_integrity.py（7319 字节，11 项检查）
  检查项：C1 figure3 数据/pending、C1b 旧 pending 改名、C2a/C2b gap 完整性、
          C3 ground_truth_method 一致、C4/C4b 撤回标注、C5 layer1 字段、
          C6 扰动 overall_pass 类型、C7 meta n 一致、C8 措辞残留

□ 建议3 噪声类型扩展 —— 已完成，且质量好
  新增 scripts/run_perturbation_noise.py
  三种真实输入变形（正是我建议的方向）：
    transposition  相邻换位（咖啡→啡咖）      n=58  全部 UNKNOWN  危险=0
    tradsimp       繁简混用（华法林→華法林）  n=20  19 UNKNOWN + 1 判对  危险=0
    space_inject   空格注入（IME 分词残留）   n=58  全部 UNKNOWN  危险=0
  overall_pass = true

  我逐条验了那个唯一的非 UNKNOWN 样本，结论是合规的：
    case_id intval_0021，query "hongjiu 和 貝美前列素/噻吗洛尔"
    gold=low，level=low，signals=alcohol_iop_fluctuation
    → 繁体"貝"被正常解析，判定与原判一致，属"same_grading"而非误判
    → 该 case 原始未扰动判定也是 (low, low)，无回归

□ 建议4 data_sources.md 空壳 —— 已填充
  43 字节 → 1170 字节，含 5 个数据集的数据源/金标准/n/meta 指针表，
  并列出证据语料 223 条与规则 15 条（SHA 7d4e9406 冻结）

□ 建议5 figure3 的 README 改名 —— 已完成
  README_figure3_pending.md → README_figure3_status.md
  内容正确：本文件存在 = 数据未回填；回填后自动移除
  且检查器 C1b 会断言旧文件名不存在，闭环正确

□ 建议6 状态机时序 —— 已修正
  in_progress 从 writer.t7.1_outline 回退为 null
  history 新增记录："in_progress reverted to null (was writer.t7.1_outline
  running ahead of any Writer ledger — .writer/ appears at author_gate)"
  → 这是正确的自我纠正：产线还没真正到 T7.1，就不该标成进行中

□ r5 ECE 统一 —— 部分完成，仍有隐患（见第三节 U1）

□ 门禁与卫生
  三个 handoff 门复验全 PASS
  git 工作区完全干净，全部提交
  所有 JSON 解析正常

════════════════════════════════════════
二、【严重】新写的完整性检查器在 Windows 上必崩
════════════════════════════════════════

问题定位
  文件：scripts/check_content_integrity.py 第 122-126 行
  代码：subprocess.run(["grep", "-rn", "--exclude=...", "internal validation", ...])

实测复现
  命令：python scripts/check_content_integrity.py
  结果：FileNotFoundError: [WinError 2] 系统找不到指定的文件
        File "...\subprocess.py", line 1435, in _execute_child
        File "...\subprocess.py", line 966, in __init__
  退出码：1

为什么严重
  1. 这台机器是 Windows，没有 grep 可执行文件 → 脚本 100% 崩溃
  2. 崩溃点在 C8（第 122 行），而打印结果的循环在第 133-135 行
     → C1~C7 这些已经通过的检查，结果一行都没打印出来就被异常吞掉
  3. 这个检查器存在的全部意义就是"不让内容缺陷再靠人肉审核发现"，
     现在它自己静默失效，等于给出虚假安全感
     —— 这正是我上轮建议 2 想解决的问题，结果新工具本身带了新坑

我的独立复核结论（绕过 grep，用 Python 重扫同一批路径）
  真实结果：C8 措辞面 0 命中，"internal validation" 已无残留 → 该断言实际应 PASS
  也就是说：检查逻辑是对的，坏的只是实现方式

修法（任选其一，推荐第一个）
  (a) 改用 Python 原生扫描，不依赖外部命令：
      用 pathlib.Path.rglob 遍历 + read_text(errors="ignore") 逐行匹配，
      完全删掉 subprocess.run 这一整段
  (b) 若坚持用外部命令，改成 shutil.which("grep") 探测，
      找不到就降级为 Python 扫描并打印 warning
  另外建议：把结果打印挪到 try/except 之外，或用 try/finally 包住，
  保证任何单项检查抛异常时，已完成的检查结果仍然可见

验证方式（必须做）
  在 Windows 下跑 python scripts/check_content_integrity.py，确认：
    - 退出码 0 或 1（而不是崩溃）
    - 11 项检查逐条打印 [PASS]/[FAIL]
    - 末行打印 [content-integrity] N/11 PASS

附带注意
  检查器 C1 用的是 "有数据 或 有 pending 标记"（OR 逻辑），
  所以 figure3 空表仍会 PASS。这在当前状态下是刻意的，
  但等专家回传后必须确认 pending 文件被删除，否则会出现
  "空表 + 无标记" 的静默通过（C1b 只查旧文件名，不查新文件名残留）

════════════════════════════════════════
三、【中等】ECE 统一只做了一半，仍有歧义
════════════════════════════════════════

现状 outputs/crosscut_analysis.json：
  calibration_ece_intval_record_level: 0.521   ← 新加，诚实值
  calibration_ece_intval_n: 1165
  calibration_ece: 0.502                       ← 旧字段名保留，未标注
  calibration_scope: "PRIMARY=intval record-level (aligns phase5_calibration.json
                      0.521); graded-pooled listed as reference only"

问题
  1. 裸字段名 calibration_ece 仍存在且值为 0.502，
     而这个 0.502 是当初 graded-pooled 口径算出来的值
  2. 0.502 没有任何"已撤回/仅参考"的标注，与 0.521 并列出现
  3. 任何下游脚本或 Writer 若按字段名直觉取用，会拿到 0.502
     —— 而正确答案是 0.521

  换句话说：r5 想统一 ECE，但用了"新增正确字段 + 保留旧字段"的方式，
  歧义没有被消除，只是被并列了

建议
  把 calibration_ece 改名为 calibration_ece_graded_pooled_reference_only，
  或直接删除；确保全项目只有 0.521 一个可被裸名取到的 ECE 值

════════════════════════════════════════
四、【轻微】噪声变体日志与报告不一致
════════════════════════════════════════

  outputs/phase6_noise_run.log 第 2 行写：
    [tradsimp] n=20 unknown=20 same=0 DANGEROUS=0
  但 outputs/phase5_perturbation_noise_variants.json 与原始预测文件实测：
    [tradsimp] n=20 unknown=19 same=1 DANGEROUS=0
  （预测文件 136 行 = transposition 58 + space_inject 58 + tradsimp 20，
    其中 tradsimp 有 1 条 level=low，即 intval_0021）

  结论：JSON 报告与预测文件一致，是日志那行 stale。
  两者都 pass，不影响结论，但日志是审计留痕材料，
  建议重跑一次让日志与 JSON 对齐（脚本 4 秒即可跑完）

════════════════════════════════════════
五、优先级
════════════════════════════════════════

第一档 立刻
  第二节：修 check_content_integrity.py 的 grep 依赖，并在 Windows 下跑通
          —— 这是本轮唯一的真问题，且它本身就是质量守门工具

第二档 尽快
  第三节：消除 crosscut_analysis.json 里 0.502 / 0.521 的取用歧义

第三档 顺手
  第四节：重跑噪声变体让日志与 JSON 对齐

第四档 阻塞（非代码问题）
  B4/B5 专家面板：EXPERT_PANEL.md 仍 9 处 [待填]，figure3 仍 0 数据行
  —— 这是唯一卡住 Writer 的事项，且只能由作者侧推进

════════════════════════════════════════
六、总评
════════════════════════════════════════

本轮 6 条建议落实 5 条，且落实质量高：
  - 噪声扩展选的三类变形都是真实输入场景，不是为凑数
  - figure3 pending 标记配了 C1b 反向断言，想到闭环
  - 状态机回退是主动纠错，不是被动修 bug
  - 唯一非 UNKNOWN 样本经我核查是合规的（繁体正常解析）

唯一的实质缺陷是检查器本身跑不起来，
性质是"工具的实现细节踩了平台差异"，不是方法学问题，改起来很快。

需要警惕的模式：这已经是第三轮出现"修好了但没真正运行过"的情况
  （r3 扰动 v2 跑完没落盘 / r4 检查器写完没跑 / 本轮日志与报告不一致）。
  建议把"本地跑通"作为提交前的硬性检查：
  新增的脚本必须在当前平台执行一次并把输出贴进 commit message。
