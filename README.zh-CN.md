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

- **Sprint-1（进行中）**：启动红队证据审计、词块数学理论、`L2-P1..P5` 规范、双语仿真器、`M=15` 等时基准、多源 L2 公开数据搜寻与鬼脑审批闭环。

## License

[MITNC-1.0](LICENSE) — 详见 [NOTICE.md](NOTICE.md)。
