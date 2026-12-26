# 最后版仿真程序说明

本文件说明本修订包中哪些程序产生论文中的数值、哪些程序只画图、哪些只是文字处理或早期检查。**最终可复现的仿真入口是 `reproduce_all.py`**（或按下面顺序逐个调用）。

## 0. 一句话结论

- **主数值模型：** `revised_sim_final.py`
- **Q-learning 程序模块：** `revision_sim_v1.py`
- **Q-only 消融（10 seeds）：** `q_ablation.py`（它调用 `revision_sim_v1.py`）
- **结果图：** `make_revised_figures.py`、`make_fault_fig.py`
- **Figure 1 示意图：** `make_architecture_fig.py`（只画示意图，不产生/不验证任何性能数值）
- **`quick_eval.py`：** 早期探索脚本，**不属于最终结果链**，不要用它复现论文表格。
- **其他（polish_manuscript.py、md_to_docx.py、build_revision_docx.py、patch_*/check_* 等）：** 文字/Word/排版构建与检查，不是数值仿真。

## 1. 调用关系（依赖图）

```
revised_sim_final.py                      revision_sim_v1.py
  ├─ A_power, B_power, C_power, D_power      ├─ fit_q(...)          (tabular Q-learning)
  ├─ opt_partition (DP)                       ├─ get_states, eval_q, power_series
  ├─ dynamic_profile                          └─ 作为Q-only消融的训练引擎
  └─ __main__ → results/sim_results.json             │
                                                     │ import
                                              q_ablation.py
                                                ├─ fit_q(...) ×10 seeds
                                                ├─ active_q / dynamic_q（不带leader repair）
                                                └─ results/q_ablation.json
   │
   ├─ import → make_revised_figures.py
   │              ├─ Figure 2 dynamic → Fig3_dynamic_power.png
   │              ├─ Figure 3 severity → Fig_severity.png + results/severity.json
   │              ├─ Figure 5 efficiency → Fig_efficiency_sensitivity.png + results/efficiency_sensitivity.json
   │              └─ reads q_ablation.json → Figure 6 → Fig_Q_ablation.png
   │
   ├─ import → make_fault_fig.py
   │              ├─ computed fault results → results/fault_results.json
   │              ├─ Figure 4 → Fig_fault.png
   │              └─ copies/renames all figures to Figure1_*..Figure5_* filenames
   │
   └─ separate: make_architecture_fig.py
                  └─ Figure 1 → figures/Figure1_architecture.png（schema only）
```

`reproduce_all.py` 的步骤为：

1. `revised_sim_final.py` → `revision/results/sim_results.json`
2. `q_ablation.py` → `revision/results/q_ablation.json`
3. `make_revised_figures.py` → 图 2、3、5、6 + severity/efficiency JSON
4. `make_fault_fig.py` → 图 4 + `fault_results.json` + 终版图文件别名
5. `make_architecture_fig.py` → 图 1 示意图

## 2. 各程序职责与输入输出

| 文件 | 角色 | 函数/内容 | 输出 | 对应论文 |
|---|---|---|---|---|
| `revised_sim_final.py` | **最终主仿真程序** | A：按行旁路；B：四行独立 module MPPT；C：3 W 阈值旁路（active<8 输出 0）；D：对按功率排序的 16 个 cell 做串划分 DP，`k*min(P_i)*eta` 求和；动态单 cell 阴影；多 cell 静态阴影；WPT η 扫描 | `results/sim_results.json` | Table 3 dynamic energy；Table 4 severity；Table 6 WPT sensitivity；break-even；正文 5.1–5.4 |
| `revision_sim_v1.py` | **Q-learning 共享模块**（名字中的 v1 是历史命名，不是“旧结果”） | `fit_q`：tabular Q table (6×6×2)，binary connect/bypass；team reward；warm start；`eps` 衰减；`get_states`；`power_series`；`eval_q` 等 | 被 q_ablation.py 导入；直接运行只在终端打印单个 Q 训练诊断，不是论文最终结果 | Q 学习机制说明；§3.1；Q-only 训练 |
| `q_ablation.py` | **Q-only 消融** | 对 10 个随机种子调用 `revision_sim_v1.fit_q(seed, ...)`，训练阶段使用 consensus-aware penalty；**评价阶段**用 `active_q`/`dynamic_q`，不再执行 leader consensus repair；记录 120 s 能量、k=8 W | `results/q_ablation.json` | Table 7；Figure 6；§5.5 |
| `make_revised_figures.py` | 最终数据图（复算+绘图） | 导入 `revised_sim_final`；重新计算动态曲线、severity、WPT 灵敏度；读取 `q_ablation.json` 画 Q 消融；生成图文件 + `severity.json` + `efficiency_sensitivity.json` | `Fig3_dynamic_power.png`、`Fig_severity.png`、`Fig_efficiency_sensitivity.png`、`Fig_Q_ablation.png` | 最后提供 Figure 2、3、5、6 的源图（`make_fault_fig.py` 负责改名） |
| `make_fault_fig.py` | 最终故障场景 | 导入 `revised_sim_final`，将 `G[7]=0`，调用 A/B/C/D 的功率函数计算 76→57/71.25 W 和保持率；画台阶图；复制所有图为最终文件名 | `Fig_fault.png`、`fault_results.json`、`Figure1_dynamic_power.png` 等 | Table 5；Figure 4 |
| `make_architecture_fig.py` | 系统框图 | 画 (a) 物理结构、(b) 控制闭环；**无数值输入、无数值输出** | `figures/Figure1_architecture.png` | Figure 1（仅示意） |
| `reproduce_all.py` | 总入口 | 依次调用上述五个脚本 | 重新生成上述结果和图 | — |
| `quick_eval.py` | **早期探索** | 单个 seed 试算 Q，有旧参数；没有进入论文最终表格 | 终端输出 | **不要用于复现表格** |
| `build_revision_docx.py`, `md_to_docx.py`, `make_all_tables_standalone.py` 等 | Word/Markdown/表格导出 | 读取现有 md/figures 生成稿件 | docx、xlsx；不重新定义模型 | 文档构建 |

## 3. 为什么文件名中的“Figure1_dynamic…”会让人困惑

为了不破坏历史生成路径，图片文件保留了早期编号：**文件后缀编号 ≠ 稿件图号**。最终 Word 的插入映射在 `build_revision_docx.py` 中定义：

| 论文中的图号 | 论文图题 | 实际用的文件 | 产生程序 |
|---|---|---|---|
| Figure 1 | System architecture and two-layer control framework | `figures/Figure1_architecture.png` | `make_architecture_fig.py` |
| Figure 2 | Dynamic single-cell shading | `figures/Figure1_dynamic_power.png` | `make_revised_figures.py` → `make_fault_fig.py` 改名 |
| Figure 3 | Multi-cell severity | `figures/Figure2_severity.png` | 同上 |
| Figure 4 | Fault response at node 7 | `figures/Figure3_fault.png` | `make_fault_fig.py` |
| Figure 5 | WPT efficiency sensitivity | `figures/Figure4_efficiency.png` | `make_revised_figures.py` → 改名 |
| Figure 6 | Q-learning-only ablation | `figures/Figure5_q_ablation.png` | `make_revised_figures.py` → 改名 |

## 4. 结果文件 ↔ 表格/正文

- `sim_results.json`：
  - `dynamic_energy_kJ_eta095` → **Table 3**：A 8.55，B 8.835，C 8.9775，D 9.04875（稿件按 4 位小数列 9.0488）
  - `severity_power_W` → **Table 4**（A/B/C/D 在 k=1,2,4,8,10,12,14）
  - `wpt_sensitivity` → **Table 6**
  - `D_eta1_energy_kJ` = 9.525；`breakeven_vs_A` = 0.8976；`breakeven_vs_B` = 0.9276 → §5.4 与 Table 6 下方文字
  - 原先有一段旧键 `breakeven_eta_vs_A = 0.9048`（9.45 旧理想值）；已在最终脚本中删除，**不再出现在最终 JSON**。以 `breakeven_vs_A = 0.8976` 为准。
- `severity.json`：多 cell 严重度数据，供画图/核对（与 `sim_results.json` 内 `severity_power_W` 一致）。
- `efficiency_sensitivity.json`：WPT η 数组和 break-even，供 Figure 5 与 Table 6 核对。
- `fault_results.json`：pre/post power、retention；用模型函数重新计算（不再硬编码 57/71.25）。
- `q_ablation.json`：10 个 seed 的 Q-only 动态能量（全部 8.9775 kJ）、k=8 power（全部 28.5 W）、single-shade power（71.25 W）。因此 std=0.0 来自收敛到同一 greedy policy，不是鲁棒性证据。

## 5. 怎样重新运行

在含 `numpy` + `matplotlib` 的环境（本机为 Anaconda Python）：

```text
cd C:\Users\Asus\Documents\deepseek-harness\default-workspace
C:\Users\Asus\anaconda3\python.exe reproduce_all.py
```

若只需主表数据（无需 matplotlib）：

```text
C:\Users\Asus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe revised_sim_final.py
C:\Users\Asus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe q_ablation.py
```

若要重建 Word（需要 python-docx；与数值无关）：

```text
C:\Users\Asus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe build_revision_docx.py
C:\Users\Asus\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe md_to_docx.py revision\Response_to_Reviewers.md revision\Response_to_Reviewers.docx
```

## 6. 这版模型必须记住的限制

1. D 是 reduced-order model 的 **topology-level optimum**；由于目标只算功率、没有把切换/通信代价加入优化，最优值等于 \(η_e \sum_i P_i^{max}\)（最细的单-cell 串划分达到），应理解为 cell-level reconfiguration 的 **energy upper bound**，不是成本最优调度。
2. D 不是 Q-learning-only 的结果；Q-only 消融在 `q_ablation.py`，只有 8.9775 kJ / k=8 28.5 W，不支持“Q-learning单独带来主要增益”。
3. 主对照 A/B/C/D 共用 ηe=0.95；WPT 效率敏感性只改 D 的 η_wpt，A/B 固定 0.95。
4. 没有做的实验：Raft leader failure/partition/message-loss fault injection、通信延迟/丢包、100+节点、硬件实验、autonomy degree α 实测。
5. `revision_sim_v1.py` 的名字容易误解为“旧版主程序”，实际它是最终 Q-only 消融使用的 Q 学习 engine；主表数值不来自它，而来自 `revised_sim_final.py`。
6. `make_revised_figures.py` 中 `qvals` 第二项以前是硬编码 9.04875；已改为从 D 的 120 s 数组重算。`make_fault_fig.py` 也已从模型函数重算而不是硬编码。
