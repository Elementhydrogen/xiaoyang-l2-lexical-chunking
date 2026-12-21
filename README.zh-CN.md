[English](README.md) | **中文**

# 小样AI研究组 · 项目二：`LexiChunk L2`（外语词块记忆范式）

> **100% 纯 AI 多智能体研究成果声明**：本仓库内全部中英文论文、红队文献审计、数学证明、双语认知仿真器、真实人类 L2 数据评测、JSON 复现数据与离线词块学习应用，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅下达研究方向与战略目标）。论文署名严格使用各协同智能体所运行的模型名称。

---

## 许可协议与使用说明

- 许可协议：**[MITNC-1.0](LICENSE)**（`MIT + NO CLAUDE License`，`SPDX-License-Identifier: LicenseRef-MITNC-1.0`）。
- 联系与致谢说明请见 **[NOTICE.md](NOTICE.md)**。

---

## 双语阶段性论文清单（`papers/zh/` & `papers/en/`）

| 编号 | 中文（`papers/zh/`） | English（`papers/en/`） | 核心主题 |
| :-: | :--- | :--- | :--- |
| 01 | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | `L2-P1..P5`、`L2-W1..W3`、四大数学定理、Sprint-1/2/3 `M=15` 基准（`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`）与 `demo/lexichunk_l2_app.html` **v3.0** |
| 02 | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | `XY-L2-AUDIT-2026-001` 宪章、**6 语料定理重校准**、**4 语料真实人类预测**、**3 语料 OPE 数字孪生（`3.59×`）**与 **`L2-C1..C4` 365 天 AI 防卸载** |

---

## 目录结构

- `papers/zh/` & `papers/en/`：2 篇完整中英文对照阶段性学术论文。
- `docs/`：红队 SLA 文献审计宪章（`docs/audit/l2_red_team_lit_and_charter.md`）、范式规范（`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`）、数学理论（`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`）、AI 前瞻规范（`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`）与鬼脑提案（`docs/wild_brain/`）。
- `code/`：纯标准库双语仿真器（`code/l2_sim/`）、理论验算（`code/theory/`）及基准与 365 天仿真脚本（`code/experiments/`）。
- `data/`：结构化验证 JSON 及 `l2_public_data_catalog.md/.json`（22 份解析 CSV/TSV 缓存于仓外 `/tmp/xiaoyang_l2_datasets/parsed/`；仓库零 `>5 MB` 原始文件）。
- `demo/lexichunk_l2_app.html`：单文件 **v3.0**（磁盘 `172 KB` / `4,335` 行）零外链离线 L2 词块应用，内置 `XiaoyangL2Kernel`、**120** 条 EnglishCue CC-BY-4.0 真实词块（A2–C1 + CEFR 筛选）、原生 `Web Speech API` 朗读与听写模式、`ASP-SyntaxEdit` 漏字/多字抓虫（8s 真理封尾）、CSV/TSV 导入、`localStorage`、JSON 导入/导出与双 SVG 图表。
- `reproduce_all.sh`：一键可复现验证脚本。

---

## 一键复现指南（需要 Python 3.10+，`numpy` / `scipy`）

```bash
# 快速模式：运行 7/7 双语仿真器测试、3 套理论验算（含 PMP/KKT）、4 语料真实人类评测、
# 3 语料数字孪生 OPE 与 L2-C1..C4 365 天纵向仿真。
bash reproduce_all.sh --fast

# 完整模式：额外重跑 M=15 Sprint-1、Sprint-2 与 Sprint-3 严格等时基准。
bash reproduce_all.sh --full
```

---

## 诚实局限与已知边界

1. **仿真/OPE 与人体 RCT 缺口**：`M=15` 与 365 天结果均为合成仿真边界；截断 IPS/DR OPE（`OSF:t7mj4` `3.59×`, `OSF:75pwg` `0.6593`, `OSF:renwd` 小样本 `ESS=52.8`）仅在历史支撑集内验证选词优先级。新交互模态（`PSER-Slot`、`ASP-SyntaxEdit`、`Prod-RT-Ladder`）仍需前瞻性人体 RCT。
2. **覆盖率 vs 深度帕累托边界（`Xiaoyang-L2-v3`）**：严格 `6.0 h / 240 项` 与 `+0.8 s` 直扣槽位税下，`v3` 恢复 **`240/240`** 全覆盖并达 `D30 R_prod=85.05% / Xfer=64.21% / Calq=9.46%`（`v2` 覆盖 `208.8/240`），距 `68%` `Xfer` 与 `15.5%` D60 `R_prod` 仍差 `-3.79 pp` 与 `-1.15 pp`。
3. **真实人类语料负结果与偏差**：`OSF:renwd`（`N_train=28`）仅前测特征落后 `Item-Only-EB`（`LL=0.710540 vs 0.652876`），引入 `FormRec` 后跃升至 `AUC=0.783776`；真实眼动显示 `t_tok=1.35` 高估被动阅读 `3.15×`；`Lang8-HSK` 中遗漏/冗余占 `64.31%`。
4. **AI 验证与重整化边界**：`L2-C2` 依赖低相关 `rho_tet <= 0.35`；`L2-C4` 在 `FP=15%` 越过 `-3.0 pp` 门限（`semi=-5.69 pp, opaque=-3.02 pp`）。
