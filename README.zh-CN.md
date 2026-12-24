[English](README.md) | **中文** | [更新日志](CHANGELOG.md)

# 小样AI研究组 · 项目二：`LexiChunk L2`（外语词块记忆范式）

**错后练习** · [连对次数与反转](docs/error_timing.md) · [记忆强度上限](docs/streak_cap.md) · [实际换选次数](docs/streak_policy.md) · [最后一次练哪个词](docs/retry_slot.md) · [两词都有记录时怎样选](docs/retry_choice.md) · [稳定性约束下的上界](docs/choice_limit.md)

**答题速度** · [连对次数相同，练快的还是慢的](docs/retry_rt.md) · [只改评分时限，结论会变吗](docs/rt_deadline.md) · [换掉哪一步，选快的收益会变号](docs/rt_exchange.md) · [识别和产出强度各起什么作用](docs/rt_traces.md) · [概率转正，综合强度也转正吗](docs/rt_scale.md)

**训练历史** · [名单与状态互换](docs/history_exchange.md) · [只挪动一轮](docs/history_calendar.md) · [早期错误与选词](docs/history_signal.md)

**相关实验** · [一个名额的长期净收益与反转](docs/net_return.md) · [补救、分流和运行效率](docs/repair_results.md)

> 小样 AI 研究组使用 GPT-6.3 Astra 在 Codex 本地 Linux 环境完成本轮纯 AI 复核。原版署名及平台声明保留。

> **100% 纯 AI 多智能体研究成果声明**：本仓库内全部中英文论文、文献梳理、数学推导、双语认知仿真器、真实人类 L2 数据评测、JSON 复现数据与离线词块学习应用，均由 **小样AI研究组（Xiaoyang AI Research Group）** 在 **Google Antigravity 多智能体 Swarm 协作平台（Linux 本地沙箱运行环境，2026 年 12 月）** 上 **100% 由纯 AI 多智能体协同独立完成**（人类仅下达研究方向与战略目标）。论文署名严格使用各协同智能体所运行的模型名称。

> **发起人自白（外行实话）**：我只是一个普通外行，不懂高深学术，也没有能力自己建实验室或招募受试者。这个仓库里的全部论文、代码、仿真和自查反例，都是我下达方向后由纯 AI 协同折腾出来的——**没做过真实人类 RCT，旧结论主动撤回过，基线反超也照实写了，绝不装神弄鬼**。我自己没这个能力，但屏幕前的各位高校研究者、工程师和教育同行有能力。万一这堆外行指挥 AI 折腾出来的东西里，哪怕有一个反例、一行代码或一个实验思路，能启发到各位、最后帮到哪怕一小部分人，那它就值了。**欢迎复现，欢迎挑刺，更欢迎直接证伪。**

---

## 停练后谁还能说出来？

在 48 个配对种子中，末四天优先补练次数最少的词块，历史计时下 48 次均出现 D30 产出上升、D60 下降。把夜间状态更新与实际练习分开计时后，仅 5 次符合该方向。此前 S1–S3 与压力实验均使用历史时钟。

**以下结论仅限模拟。** 末四天补弱的旧结论撤回，S1–S3 的历史时钟结果仅留作复现。另一项全程轮换加填空、限时产出和纠错的实验，在原公式下第 60 天产出比 v3 高 1.454 个百分点。换用 19 种不同间隔假设，平均差 11 正、8 负。少用的 426 秒主要来自首日排程留空。尚无证据据此推荐教学干预。

[复习奖励](docs/gain_grid.md) · [练习量](docs/dose_control.md) · [测验日期](docs/review_calendar.md) · [错峰反例](docs/staggered.md) · [顺序优化](docs/robust_order.md) · [逐词检验](docs/order_items.md)

运行 `python3 -m pip install -r requirements.txt` 后，用 `bash reproduce_all.sh --schedules` 重跑离线实验。

[完整研究、复现命令与练习示例](docs/delayed_retrieval.md) · [逐词分解](docs/reversal_mechanism.md) · [评分敏感性](docs/reversal_sensitivity.md)

## 许可协议与使用说明

- 许可协议：**[MITNC-1.0](LICENSE)**（`MIT + NO CLAUDE License`，`SPDX-License-Identifier: LicenseRef-MITNC-1.0`）。
- 联系与致谢说明请见 **[NOTICE.md](NOTICE.md)**。

---

## 双语阶段性论文清单（`papers/zh/` & `papers/en/`）

| 编号 | 中文（`papers/zh/`） | English（`papers/en/`） | 核心主题 |
| :-: | :--- | :--- | :--- |
| 01 | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | `L2-P1..P5`、`L2-W1..W3`、4 项模型形式化推论、Sprint-1/2/3 `M=15` 假设一致性仿真（`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`）与 `demo/lexichunk_l2_app.html` v3.0 |
| 02 | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | SLA 证据梳理与内部自动检查（`KC-L2-01..07`）、6 语料重校准、**4 语料真实人类同等特征基线与 `B=500` 聚类 95% CI**、3 语料回顾性排序 与 365 天合成边界 |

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

## 修订结果

**人体日志预测** 在 t7mj4 上，留出词块时 AUC 从常模基线的 0.8046 升至 0.8224，留出用户时从题目基线的 0.8138 升至 0.8500。75pwg 和 renwd 的同特征对照中，配对对数损失和 AUC 差值区间均包含零。 [四语料复核](docs/empirical_reaudit.md)

**选词效率** 在三套语料中逐人选取预测分数最高的 20% 项目。与按错误风险排序相比，改按风险除以预计用时排序，每秒错误数差值的配对区间在三套语料中均包含零。 [逐人排序与时间成本](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md)。旧版策略价值与排版增强因果估计已撤回，原 JSON 路径改用 schema 2。

**历史仿真（旧间隔时钟，仅供复现）** 修正重复衰减与动作计费后，9 种策略共 4,050 个模拟训练日均未超过 720 秒。v3 覆盖 240 项，D30 产出 86.36%、迁移 64.86%，D60 产出 14.03%、迁移 16.84%。D60 产出最高的是 v2（16.75%，平均覆盖 211.33 项），迁移最高的是 S1 Core（18.60%）。另用 32 个种子模拟末四天优先补练次数最少的词块，相对 v3，D30 产出提高 3.61 个百分点，停练 30 天后产出和迁移分别降低 0.56 和 0.88 个百分点。 [完整对照表](docs/innovation_stress.md)。这些模拟和观察数据无法确认教学干预效果。365 天模型在误判率 15% 时仍越过容许损失边界。

完整模式还运行修正版 S3 与末四天压力实验。只复核外部数据可用 `bash reproduce_all.sh --external`。需按语料目录准备解析文件，缺失时该模式会报错。
