# Online simulation code

This archive contains the complete simulation and plotting code for the revised manuscript:

**Cell-Scale Wireless Reconfigurable Photovoltaic Network for Energy Autonomy Based on Consensus-Q-Learning Joint Optimization**

## Quick start

Requirements: Python 3 with `numpy` and `matplotlib` (see `requirements.txt`).

From this directory, run:

```text
python reproduce_all.py
```

This runs, in order, the final deterministic comparison, the Q-learning-only ablation, and the figure-generation scripts. Outputs are written to `revision/results/` (JSON) and `revision/figures/` (PNG).

## Files

| File | Role |
|---|---|
| `revised_sim_final.py` | **Main final simulation.** Defines A/B/C/D power models, `opt_partition` DP, dynamic single-cell shading, multi-cell severity, WPT-efficiency sensitivity; writes `sim_results.json`. |
| `revision_sim_v1.py` | Q-learning implementation used by the Q-only ablation: tabular Q (6×6×2), `fit_q`, state quantization, action evaluation. `v1` is a historical file name; this is the final Q module, not an alternative main model. |
| `q_ablation.py` | Q-learning-only ablation over 10 seeds; imports `revision_sim_v1`; writes `q_ablation.json`. Evaluation uses raw greedy Q actions without leader consensus repair. |
| `make_revised_figures.py` | Recomputes data curves and plots Figures 2, 3, 5, 6; writes `severity.json` and `efficiency_sensitivity.json`. |
| `make_fault_fig.py` | Computes node-7 fault powers from the model functions (no hard-coded power values), plots Figure 4, writes `fault_results.json`, and copies figures to final filenames. |
| `make_architecture_fig.py` | Draws Figure 1, a schematic only; no numerical results. |
| `reproduce_all.py` | Runs all scripts above in the correct order. |
| `SIMULATION_PROGRAMS_GUIDE.md` | Detailed Chinese guide to the dependency structure and output-to-table mapping. |
| `revision/results/` | JSON results used to verify the manuscript: `sim_results.json`, `severity.json`, `efficiency_sensitivity.json`, `q_ablation.json`, `fault_results.json`. |
| `revision/figures/` | Generated figure files; see the filename-to-final-figure mapping below. |

## Output-to-manuscript mapping

Path names keep the historical order (the file-name number is NOT always the manuscript figure number; `build_revision_docx.py` in the full revision package defines the final insertion):

| Manuscript figure/table | Source |
|---|---|
| Table 3 (dynamic 120-s energy) | `revision/results/sim_results.json` → `dynamic_energy_kJ_eta095` |
| Table 4 (multi-cell severity) | `revision/results/sim_results.json` → `severity_power_W`; also `severity.json` |
| Table 5 (fault recovery) | `revision/results/fault_results.json` (computed by `make_fault_fig.py`) |
| Table 6 (WPT sensitivity) | `sim_results.json` → `wpt_sensitivity`; `efficiency_sensitivity.json` |
| Table 7 (Q-only ablation) | `q_ablation.json` |
| Table 1 (literature comparison) | hand-curated, no simulation |
| Table 2 (parameters) | model parameter list, no data generation |
| Figure 1 | `figures/Figure1_architecture.png` (schematic only) |
| Figure 2 | `figures/Figure1_dynamic_power.png` |
| Figure 3 | `figures/Figure2_severity.png` |
| Figure 4 | `figures/Figure3_fault.png` |
| Figure 5 | `figures/Figure4_efficiency.png` |
| Figure 6 | `figures/Figure5_q_ablation.png` |

## Interpretation notes and limitations

- **D is not a Q-learning-only result.** It is the topology-level optimum of the reduced-order model. With the power-only objective used in the reported comparisons (switching/communication costs omitted from optimization), the optimum equals \(\eta_e \sum_i P_i^{\max}\) and is attained by fine partitions (ultimately singleton strings). D should therefore be read as an energy upper bound for cell-level reconfiguration, not as a cost-optimal switching schedule.
- **Q-only ablation:** `q_ablation.py` trains Q tables with the shared team reward and consensus-aware penalty used in the ablation protocol, then evaluates the greedy Q policy without the leader's consensus repair. Its output is 8.9775 kJ over 120 s and 28.5 W at k=8 across 10 seeds; the full consensus-repair result is 57 W at k=8. The zero standard deviation reflects convergence to the same greedy policy, not statistical robustness.
- **Common efficiency:** A/B/C/D use the common effective efficiency 0.95 in the control comparison; the WPT sweep varies only D's efficiency while A/B remain at 0.95.
- **Not implemented / not validated:** Raft leader-failure, network-partition and message-loss experiments; communication latency and packet loss; >100-node tests; hardware measurements; empirical estimation of the autonomy degree alpha. These are stated as limitations in the manuscript.
- **Old exploratory scripts** (`quick_eval.py`, any `diag_*`, `patch_*`, `check_*` files in the working directory) are not part of this archive and should not be used to reproduce the paper.
