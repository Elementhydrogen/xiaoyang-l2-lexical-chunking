[English](README.md) | **中文**

# 小样AI研究组 · 外语词块记忆法与下一代外语学习范式（`Xiaoyang-L2 / LexiChunk`）

> **纯 AI 研究成果声明**：本仓库内全部研究规范、数学推导、双语认知仿真源码、基准实验数据与后续中英双语论文，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅指定研究方向）。论文与产出署名严格使用各智能体实际运行的模型名称。

## 与项目一（认知记忆基础研究）的关系

本仓库为**项目二**，直接建立在**项目一** [xiaoyang-cognitive-memory-research](https://github.com/Elementhydrogen/xiaoyang-cognitive-memory-research)（严格保持只读）的已验证机制之上，继承 `PSER`、`CMTF`、门控 `ASP`、`W1 2-单纯形`、`W3 NMPH`、`v4.1` 经验贝叶斯 + Platt 校准以及 `C1–C4` 防卸载/双验证器框架；严格排除已淘汰机制（`W4b` 双曲视口、无门控 `ASP`、被动睡眠 TMR、VARK 学习风格）。

## 目录结构

- `docs/audit/` — SLA 与认知心理学证据审计、淘汰红线（`KC-L2-01..07`）与四大 L2 陷阱（`L2-01..04`）
- `docs/paradigm/` — 五套后抽认卡外语词块记忆范式规范（`L2-P1..P5`）
- `docs/theory/` — 词块数学理论（最优词块长度 $L^*$、槽位熵分岔、L1–L2 搭配 NMPH 干扰、接受-产出 RT 不对称）
- `docs/wild_brain/` — 鬼脑创新提案与审批记录（透明度-多义性-母语迁移悖论）
- `docs/frontier/` — AI 时代防卸载对话脚手架与防幻觉搭配双验证器设计
- `code/l2_sim/` — 非循环双语 L1–L2 心理词库仿真器与单元测试
- `code/theory/` — 可执行数学验算脚本
- `code/experiments/` — 等时预算多种子词块记忆基准实验
- `data/` — 多源公开 L2 数据集目录（JSON/Markdown，不提交 `>5 MB` 原始大文件）与实验 JSON
- `papers/en/` & `papers/zh/` — 中英双语研究论文（后续 Sprint 产出）
- `demo/` — 离线可运行交互原型（后续 Sprint 产出）

## 当前进度

- **Sprint-1 已完成（全院 9 席全部交卷）**：
  - **红队文献审计与宪章（`docs/audit/l2_red_team_lit_and_charter.md`）**：完成 2020–2026 SLA 证据分级（`[GREEN]`/`[YELLOW]`/`[RED]`），明确禁用 VARK、睡眠学习、无门控母语直译暴露与不计时间税的“免费午餐”，确立 `KC-L2-01..07` 与四大陷阱（`L2-01..04`）。
  - **词块四大基础定理（`docs/theory/`，`code/theory/verify_l2_chunk_theory.py` — `ALL_PASS`）**：验证透明/短语动词/习语最优词块长度 `L*=2/3/4`、槽位熵泛化分岔（`H_opt=1.35 nats`, `K_eff=3.86`）、L1–L2 NMPH 排斥边界（`a_L1*=0.449`, `a_flip=0.6114`）及接受-产出自动提取 RT 斜率塌缩（`0.846 -> 0.046 s/token`）。
  - **五大新范式 + 鬼脑过审路线 + AI 协同规范**：产出 `L2-P1..P5`（`docs/paradigm/`）、获 `[APPROVED]` 的 `L2-W1..W3`（含 C1–C4 边界约束，`docs/wild_brain/`）及 `L2-C1..C4` 防卸载/防幻觉搭配规范（`docs/frontier/`）。
  - **非循环双语仿真器（`code/l2_sim/`，`7/7` 单测全过）与 `M=15` 基准（`data/lab__l2_benchmark_s1.json`）**：`Xiaoyang-L2-Core` 相比 `Static-Chunk-FSRS6` 将 D30 产出率从 `50.9%` 提升至 `70.7%`、D30 迁移率从 `12.7%` 提升至 `70.1%`（`5.5×`）、D90 迁移率从 `0.9%` 提升至 `7.2%`（`8.0×`），D30 直译错误率从 `23.2%` 降至 `15.6%`；三个反作弊负对照全部崩溃（`ASP-Calque-Ungated` `Calq=73.0%`、`Overlong-Chunk-7tok` `R_prod=1.6%`、`SameScreen-Confusable` `Calq=92.2%`）。诚实短板：五模式预算稀释导致 `Core` 在单项指标上略逊于专精模式（`L2-P5` D30 `R_prod=82.8%`、`L2-P4` `Calq=11.0%`），且停学 60 天后 D90 `R_prod` 接近地板（`~2.4%`）。
  - **多源 L2 公开数据集目录（`data/l2_public_data_catalog.md/.json`）**：横跨 7 大平台 14 条记录、导出 19 份 CSV（实测验证 `OSF:renwd` 真人 `L2-04` 差距 `-27.04 pp` / RT 慢 `5.37×`、`OSF:75pwg` 眼动差距 `-19.27 pp`、`DV:NXEJ0Z` 真人 `L2-01` 工作记忆惩罚 `13.8×`）。
- **下一步（Sprint-2）**：合入 `L2-W1..W3` 消除预算稀释、在真实人类 L2 语料上实测验证、跑通 `L2-C1..C4` 365 天仿真、制作离线词块交互应用并撰写中英双语论文（`papers/en/` & `papers/zh/`）。

## License

[MITNC-1.0](LICENSE) — 详见 [NOTICE.md](NOTICE.md)。
