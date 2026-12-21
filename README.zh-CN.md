[English](README.md) | **中文**

# 小样AI研究组 · 项目二：`LexiChunk L2`（外语词块记忆范式）

> **100% 纯 AI 多智能体研究成果声明**：本仓库内全部中英文论文、文献梳理、数学推导、双语认知仿真器、真实人类 L2 数据评测、JSON 复现数据与离线词块学习应用，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅下达研究方向与战略目标）。论文署名严格使用各协同智能体所运行的模型名称。

---

## 许可协议与使用说明

- 许可协议：**[MITNC-1.0](LICENSE)**（`MIT + NO CLAUDE License`，`SPDX-License-Identifier: LicenseRef-MITNC-1.0`）。
- 联系与致谢说明请见 **[NOTICE.md](NOTICE.md)**。

---

## 双语阶段性论文清单（`papers/zh/` & `papers/en/`）

| 编号 | 中文（`papers/zh/`） | English（`papers/en/`） | 核心主题 |
| :-: | :--- | :--- | :--- |
| 01 | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | `L2-P1..P5`、`L2-W1..W3`、4 项模型形式化推论、Sprint-1/2/3 `M=15` 假设一致性仿真（`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`）与 `demo/lexichunk_l2_app.html` v3.0 |
| 02 | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | SLA 证据梳理与内部自动检查（`KC-L2-01..07`）、6 语料重校准、**4 语料真实人类同等特征基线与 `B=500` 聚类 95% CI**、3 语料 OPE 与 365 天合成边界 |

---

## 目录结构

- `papers/zh/` & `papers/en/`：2 篇完整中英文对照阶段性学术论文（已完成外部审计整改）。
- `docs/`：内部 SLA 证据梳理（`docs/audit/l2_red_team_lit_and_charter.md`）、范式规范（`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`）、解析推论（`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`）、AI 仿真规范（`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`）与设计草稿（`docs/wild_brain/`）。
- `code/`：纯标准库双语仿真器（`code/l2_sim/`）、解析核验（`code/theory/`）及基准与 365 天仿真脚本（`code/experiments/`）。
- `data/`：结构化验证 JSON 及 `l2_public_data_catalog.md/.json`（22 份解析 CSV/TSV 缓存于仓外 `/tmp/xiaoyang_l2_datasets/parsed/`；仓库零 `>5 MB` 原始文件）。
- `demo/lexichunk_l2_app.html`：单文件 **v3.0**（磁盘 `172 KB` / `4,335` 行）零外链离线 L2 词块应用，内置 120 条 EnglishCue CC-BY-4.0 词块（A2–C1）、`Web Speech API` 朗读与听写、`ASP-SyntaxEdit`（8s 封尾）、CSV/TSV 导入、`localStorage`、JSON 导入/导出与双 SVG 图表。
- `reproduce_all.sh`：一键可复现验证脚本（输出清晰可见的逐步日志）。

---

## 一键复现指南（需要 Python 3.10+，`numpy` / `scipy`）

```bash
# 快速模式（清晰日志，明确分离离线与外部数据两部分）：
#   Part A（纯离线，新克隆仓库即可直接跑通）：
#     test_l2_sim (7/7), verify_l2_chunk_theory, verify_l2_pareto_and_syntax_edit, run_l2_c1_c4_365d
#   Part B（依赖外部人类语料；缺失时打印下载指引并跳过，不直接报错）：
#     读取 $LEXICHUNK_EXT_DATA_DIR（默认 /tmp/xiaoyang_l2_datasets/parsed），存在时运行
#     verify_l2_empirical_calibration, run_l2_real_human_eval, run_l2_digital_twin_ope。
bash reproduce_all.sh --fast

# 完整模式：额外重跑 M=15 Sprint-1/2/3 假设一致性基准。
bash reproduce_all.sh --full
```

---

## 降级后的核心诚实结论与已知边界

1. **仿真/OPE 与人体 RCT 缺口**：`M=15` 与 365 天结果均为**假设一致性合成仿真边界**（不等同于人体 RCT 因果效应量）。`0.0000 pp` 随机 VARK 检查仅为**代码健全性检查**（不读取 VARK 标签的必然结果，不能证伪 VARK）。截断 IPS/DR OPE 仅在历史支撑集内验证选词优先级。
2. **真实人类数据同等特征消融（`B=500` 用户聚类 95% CI）**：
   - **`OSF:renwd` 反转**：同等并发 `FormRec` 特征下，**`Item-EB+FormRec` 在全部主指标击败 `Xiaoyang+FormRecBridge`**（`LL=0.5252 vs 0.5617`, `ECE=0.0382 vs 0.0715`, `AUC=0.8071 vs 0.7838`），证实额外前测特征在 `N_train=28` 上过拟合。
   - **`OSF:75pwg`**：同等特征 `Item-EB+EyeTRT` 已拿到 ~80% 增益（`R_rec AUC=0.8475 vs 0.8798`, `R_prod AUC=0.8543 vs 0.8755`, 14 聚类 CI 重叠）。
   - **`OSF:t7mj4`**：真·词块不重叠 Split A（`item_overlap=0`）`External-Norms-Only` `AUC=0.8046` vs `Xiaoyang` `0.8236`；`Within-Item` Split B（`item_overlap=2,742`）`Item-Only-EB` `AUC=0.8138` vs `Xiaoyang` `0.8369`（9 聚类 CI 重叠，`ECE` 小幅落后 `0.0086 vs 0.0077`）。
3. **仿真权衡**：严格 `6.0 h / 240 项` 与 `+0.8 s` 直扣槽位税下，`Xiaoyang-L2-v3` 恢复 `240/240` 全覆盖（`D30 R_prod=85.05% / Xfer=64.21% / Calq=9.46%`），但距 `68%` `Xfer` 与 `15.5%` D60 `R_prod` 仍差 `-3.79 pp` 与 `-1.15 pp`；`L2-C4` 在 `FP=15%` 越界。
