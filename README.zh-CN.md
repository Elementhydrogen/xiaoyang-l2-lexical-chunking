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
| 01 | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | `L2-P1..P5`、`L2-W1..W3`、四大数学定理、Sprint-1/2 `M=15` 等时基准（`Xiaoyang-L2-v2`）、3 负对照与 `demo/lexichunk_l2_app.html` |
| 02 | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | `XY-L2-AUDIT-2026-001` 宪章、**6 语料定理经验重校准**、**4 语料真实人类 L2 预测评测**与 **`L2-C1..C4` 365 天 AI 防卸载/双验证器** |

---

## 目录结构

- `papers/zh/` & `papers/en/`：2 篇完整中英文对照阶段性学术论文。
- `docs/`：红队 SLA 文献审计宪章（`docs/audit/l2_red_team_lit_and_charter.md`）、范式规范（`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`）、数学理论（`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`）、AI 前瞻规范（`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`）与鬼脑提案（`docs/wild_brain/`）。
- `code/`：纯标准库双语仿真器（`code/l2_sim/`）、理论验算（`code/theory/`）及基准与 365 天仿真脚本（`code/experiments/`）。
- `data/`：结构化验证 JSON 及 `l2_public_data_catalog.md/.json`（22 份解析 CSV/TSV 缓存于仓外 `/tmp/xiaoyang_l2_datasets/parsed/`；仓库零 `>5 MB` 原始文件）。
- `demo/lexichunk_l2_app.html`：单文件 **85.6 KB / 1,780 行** 零外链离线 L2 词块学习应用，内置 `XiaoyangL2Kernel`、24 条 EnglishCue CC-BY-4.0 起步词库、CSV/TSV 导入、`localStorage`、JSON 导入/导出与双 SVG 校准/衰减曲线面板。
- `reproduce_all.sh`：一键可复现验证脚本。

---

## 一键复现指南（需要 Python 3.10+，`numpy` / `scipy`）

```bash
# 快速模式：运行 7/7 双语仿真器单元测试、理论验算、6 语料重校准、
# 4 语料真实人类 L2 预测评测及 L2-C1..C4 365 天纵向仿真。
bash reproduce_all.sh --fast

# 完整模式：额外重跑 M=15 Sprint-1 与 Sprint-2 严格等时基准。
bash reproduce_all.sh --full
```

---

## 诚实局限与已知边界

1. **仿真边界与人体 RCT 缺口**：`M=15` 等时对比与 365 天 `L2-C1..C4` 结果均为合成仿真边界，**不等同于真实人类随机对照试验（RCT）的临床效应量**。
2. **预算稀释与 `Xfer` 权衡（`Xiaoyang-L2-v2`）**：`MUPS` 消除了 D30 产出与直译方面的预算稀释并将 D60 `R_prod` 推升至 `16.7%`（较 S1 Core `+70.4%`），但牺牲部分新槽位迁移 `Xfer`（D30 `56.6%` / D90 `4.8%` vs S1 `70.1% / 7.2%`），D90 `R_prod=2.75%`（达到仿真器 `3.98%` 动态断更物理上限的 `69.2%`）。
3. **真实人类语料负结果与偏差**：`OSF:renwd`（`N_train=28`）上仅用前测特征落后于 `Item-Only-EB`（`LL=0.710540 vs 0.652876`），引入接受性 `FormRec` 后跃升至 `AUC=0.783776`；真实眼动显示 Sprint-1 `t_tok=1.35` 高估被动阅读 `3.15×`；`Lang8-HSK` 中遗漏/冗余错误占 `64.31%`（替换直译占 `34.92%`）。
4. **AI 验证与重整化边界**：`L2-C2` 依赖神经与语料验证器间低相关（`rho_tet <= 0.35`）；`L2-C4` 在门控误判率达 `15%` 时越过 `-3.0 pp` 安全门限（`semi=-5.69 pp, opaque=-3.02 pp`）。
