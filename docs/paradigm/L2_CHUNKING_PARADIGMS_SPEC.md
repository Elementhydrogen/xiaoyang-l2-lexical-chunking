# 小样AI研究组 · 项目二（LexiChunk L2）五大新型外语词块记忆范式规范

**LexiChunk L2 Sprint-1 Specification: Five Post-Flashcard Lexical-Chunking Paradigms (`L2-P1` – `L2-P5`) and the `Xiaoyang-L2-Core` Unified Router**

- **作者署名**：**Gemini Neon (Medium)**（`lead-paradigm`，新记忆范式与交互组长）
- **所属机构**：小样AI研究组（Xiaoyang AI Research Group）· 项目二《外语词块记忆范式》（`LexiChunk L2`）
- **纯 AI 研究声明**：本规范为 **100% 纯 AI 多智能体协同研究成果**，运行于 Google Antigravity 多智能体 Swarm 协作平台（2026 年 12 月）。
- **下游对接方**：`@lead-lab`（`code/l2_sim/bilingual_world.py` 与 `run_l2_benchmark_s1.py`）、`@lead-theory`（四定理建模对接）、`@lead-audit`（红队 `KC-L2` 审计）。

---

## 0. 设计原则、继承清单与严格禁区（Anti-Pseudoscience & Inheritance Hygiene）

### 0.1 合法继承自项目一的胜出原语
本项目仅继承项目一经红队终审与多语料验证的胜出机制：
1. **`PSER` 渐进式语义擦除与生成式重构**（Spens & Burgess 2024; 主动提取+即时反馈 $g=0.50$）；
2. **`CMTF` 结构门控认知地图拓扑折叠**（Courellis 2024; Bakermans 2025; 施密特迟滞门控 + $K_{\text{handle}} \le 3$）；
3. **成熟度门控 `ASP-Gated` 苏格拉底抓虫**（超校正 + `KC-05` 四重防虚假记忆护栏 + `+8s` 真理封尾）；
4. **`W1` 相关失效闭合 2-单纯形（$\rho_{\text{corr}}=0.35$）与 `W3` NMPH 中度共激活信念排斥**（Ritvo 2024; Guo/Wanjia 2025; 严禁同屏并排融合陷阱）；
5. **`Xiaoyang-Observable-v4.1` 因果校准核**（双时间尺度稳定度 + 小样本经验贝叶斯收缩 + 因果 Platt 校准 + 实证 6/6 增益的 `Prior-RT` 流畅度特征）与**域隔离 `active_deck_cap`**。

### 0.2 永久禁区（严格禁止复用）
- **严禁 `W4b` 庞加莱双曲视口**（项目一 Sprint-4 终审 `REJECT`：移动端 100% 边界拥挤 + `+1.56s` 延迟）；
- **严禁无门控 `ASP` 暴露**（`P3-ASP-Ungated` `REJECT`：直接植入持续影响效应 CIE 虚假记忆）；
- **严禁被动睡眠 TMR、泛化人类行为 STC、VARK 学习风格、双耳节拍/脑波诱导**；
- **严禁“词块免费午餐”**：任何例句阅读耗时、打字/语音产出耗时、即时纠错反馈耗时与清醒静息暂停 **100% 计入每日等时预算（Equalized Time-on-Task）**。

### 0.3 四大必解 L2 物理陷阱（`L2-01 ~ L2-04`）
1. **`L2-01` Cowan 4 槽位工作记忆超载**：超过 $L > 4$ 个独立语义槽位的长整句/长词块会触发工作记忆溢出，导致编码保真度骤降与阅读时间税激增；
2. **`L2-02` 僵化固定词块（Frozen-Slot Rigidity）**：反复背诵同一固定例句导致槽位替换熵 $H(\text{slot}) \to 0$，一旦更换宾语/介词/语境，新槽位迁移率（`Xfer`）暴跌；
3. **`L2-03` L1 母语负迁移与逐字直译干扰（Calque Fossilization）**：高 L1 竞争激活 $a_{\text{L1}}$ 诱发中式/母语直译错误（如 `*open the light`、`*make a homework`、`*learn knowledge`）；
4. **`L2-04` 接受性–产出性不对称（Receptive–Productive Gap）**：传统翻卡仅训练 `L2 → L1` 识别（`R_rec`），导致学习者“看得懂但限时说不出/写不出”，限时产出率（`R_prod`）与反应时流畅度严重落后。

---

## 1. 透明度–结构度双轴全景矩阵与五大范式总览

外语词块并非均质集合，而是沿**语义透明度 $\omega \in [0, 1]$**（$\omega=0$ 完全透明，$\omega=1$ 完全不透明）与**构式可变槽位数 $k_{\text{slot}}$** 连续分布：
- **透明搭配（Transparent Collocations, $\omega \in [0.00, 0.35)$）**：如 `make a decision`、`heavy rain`、`reach a consensus`（组合语义清晰，但存在强 L1 搭配替代陷阱与僵化风险）；
- **半透明短语动词/构式（Semi-Transparent Phrasal Verbs & Frames, $\omega \in [0.35, 0.70)$）**：如 `take off`（起飞/脱衣/骤红）、`put up with`、`break down`（一词多义 + 隐喻空间延伸 + 极易与近形介词混淆）；
- **不透明习语（Opaque Idioms, $\omega \in [0.70, 1.00]$）**：如 `spill the beans`、`kick the bucket`、`bite the bullet`（整体义不可由词面推导，接近零图式任意事实，但需防逐字误解与高易混习语串味）。

| 编号 | 范式代号与名称 | 核心机制 | 靶向 L2 陷阱 | 主适用透明度域 | 典型单次计费耗时 |
| :---: | :--- | :--- | :---: | :--- | :---: |
| **`L2-P1`** | **`PSER-Slot`**<br/>渐进槽位擦除与动态变体生成 | 按掌握度梯度擦除词块内部槽位并强制注入动态新槽位变体（$H(\text{slot}) > H_{\text{crit}}$），硬锁 $L \le 4$ 槽位 | `L2-01`, `L2-02` | 透明搭配 + 半透明构式（主干） | `14.5 – 21.0 s` |
| **`L2-P2`** | **`ASP-Calque`**<br/>门控式母语负迁移抓虫 | 成熟度门控下呈现 30% 地道真搭配 + 70% L1 直译伪搭配，定位纠错 + 8s 地道真理封尾 | `L2-03` | 高 L1 负迁移透明搭配 + 半透明短语动词 | `21.0 – 26.0 s` |
| **`L2-P3`** | **`CMTF-Frame`**<br/>构式/搭配语义地图折叠 | 将多义短语动词与核心动词-介词构式映射至 2D 语义意象流形，对跨义项隐喻捷径执行 3D 物理对折（$K_{\text{handle}} \le 3$） | `L2-02`, 多义短语动词 | 半透明短语动词（主）；不透明习语自动熔断 | `22.0 – 28.0 s` |
| **`L2-P4`** | **`NMPH-MinimalPair`**<br/>最小对比搭配正交排斥 | 对高混淆搭配对（如 `make/do`、`take off/put off`）实施滞后 1–2 试次中度共激活（$a_j \in [0.30, 0.60]$）+ 正交语用信念框架（严禁同屏并排） | `L2-03`, 近形搭配混淆 | 全部易混搭配/短语动词 + 不透明习语高易混对 | `16.0 – 20.5 s` |
| **`L2-P5`** | **`Prod-RT-Ladder`**<br/>限时反应时阶梯产出训练 | 基于 `Prior-RT` 流畅度追踪的三阶限时主动产出（脚手架补全 → 限时选槽产出 → 零提示限时整块产出），打通 `R_rec → R_prod` | `L2-04`, `L2-01` | 全透明度域（巩固与自动化阶段） | `11.5 – 19.0 s` |

> **不透明习语（$\omega \ge 0.70$）的非易混补充通路**：当 `OpacityGate` 判定条目为高不透明习语且非易混（$J_{\text{sim}} < 0.45$）时，自动熔断 `L2-P3 (CMTF-Frame)`（0 秒空间税），直接复用项目一过审的 **`W2` 无错首学脚手架 + `W1` 闭合 2-单纯形三角（$\rho_{\text{corr}}=0.35$，将 3 个非易混习语按情景主题闭合）+ 域隔离 `active_deck_cap`**，随后接入 `L2-P5` 实现限时产出自动化。

---

## 2. 五大新型外语词块记忆范式精确规范

---

### 2.1 `L2-P1 · PSER-Slot`（渐进槽位擦除与动态变体生成）

#### (1) 科学依据与解决痛点
基于 Spens & Burgess (2024) 生成式图式巩固与 Nation / Ellis 的构式频率泛化理论，直接攻克 **`L2-01`（Cowan 4 槽位超载）** 与 **`L2-02`（僵化固定词块）**。传统词块卡反复呈现固定例句（如永远只练 `make a decision`），学习者形成不可拆分的冻结串；`PSER-Slot` 将词块表示为带类型化槽位的构式模板 `[V_anchor + SLOT_obj]`，按掌握度递进擦除并强制要求在**未见过的新槽位变体**（如 `make a tough decision → make a strategic compromise → make an informed choice`）上完成重构。

#### (2) 精确状态机
设词块 $i$ 的有效语义槽位数为 $L_i$（硬约束 $L_i \in \{2, 3, 4\}$），当前稳定度 $S_i$，槽位替换熵 $H_{\text{slot}, i} = -\sum_v p_v \log_2 p_v$：
- **State `S0_INIT_SCAFFOLD`（$r_i = 0$，无错首学）**：呈现完整 2–4 槽位核心词块 + L1 概念义 + 1 个高频自然搭配例句，**严禁 Trial 1 盲猜**；
- **State `S1_SURFACE_ERASE`（$r_i \ge 1, S_i < 3.0\text{ d}$，$H_{\text{erase}} = 0.30$）**：擦除 1 个功能词/冠词或边缘修饰槽（如 `make [___] decision`），即时反馈纠错；
- **State `S2_ANCHOR_ERASE_VARIANT`（$S_i \ge 3.0\text{ d}, H_{\text{slot}} < 1.2\text{ bit}$，$H_{\text{erase}} = 0.55$）**：更换未见语境槽位（`context_novelty = 1`），擦除核心搭配动词或介词槽（如 `[___] a strategic compromise`），强制学习者基于搭配约束生成；
- **State `S3_FULL_FRAME_GEN`（$S_i \ge 8.0\text{ d}$，$H_{\text{erase}} = 0.80$）**：仅给语用意图与新情景线索，要求在 $k_{\text{holes}} \le 3$ 限制下重构完整词块；
- **降档护栏（Fatigue / WM Guard）**：若 $L_i > 4$，自动切分为 $\le 4$ 槽位子块（防 `L2-01`）；若滚动 `RT > 1.38 × median_RT` 或连错 $\ge 2$，自动回退一档擦除熵。

#### (3) 100% 计费等时成本模型
$$T_{\text{P1}}(L_i, H_{\text{erase}}) = \underbrace{t_{\text{read},0} + c_{\text{tok}}\,L_i}_{\text{词块阅读税}} + \underbrace{t_{\text{gen}}(H_{\text{erase}})}_{\text{槽位生成/敲击税}} + \underbrace{t_{\text{fb}}}_{\text{即时纠错反馈}}$$
标准参数：$t_{\text{read},0}=2.5\text{ s}$，$c_{\text{tok}}=1.2\text{ s/slot}$（$L_i \in \{2,3,4\} \implies 4.9\text{–}7.3\text{ s}$），$t_{\text{gen}} \in [6.0, 10.5]\text{ s}$，$t_{\text{fb}}=3.5\text{ s}$；总计 **`14.5 – 21.0 s`**（100% 计入预算）。

#### (4) 适用域与可证伪验收标准
- **适用域**：透明搭配（$\omega < 0.35$，主干）、半透明短语动词（$0.35 \le \omega < 0.70$）；对高不透明不可拆分习语（$\omega \ge 0.70$，如 `kick the bucket`）自动锁定为整块擦除，禁止非法拆分内部槽位。
- **验收标准 / Kill Criteria (`KC-L2-P1`)**：
  1. 在等时 6.0h 预算下，D60/D90 **新槽位迁移率（`Xfer`）** 必须显著高于 `Static-Chunk-FSRS6`（$\ge +8.0\text{ pp}, p < 0.01$）且 D90 `R_rec` 不低于 `Isolated-Word-FSRS6`；
  2. 若因擦除过深导致训练期单次正确率 $< 55\%$ 或因阅读税过高导致 D90 单位小时留存低于 `Static-Chunk-FSRS6`，立即淘汰或下调 $H_{\text{erase}}$ 上限。

---

### 2.2 `L2-P2 · ASP-Calque`（门控式母语负迁移抓虫）

#### (1) 科学依据与解决痛点
继承项目一 `ASP-Gated` 的超校正效应（Hypercorrection）与 Ecker et al. (2022) 防 CIE 四重护栏，专攻 **`L2-03`（L1 逐字直译/母语负迁移化石化）**。中式/母语直译（如 `*do a decision`, `*open the TV`, `*big rain`）在 L1 高频激活下具有极高主观流畅度，仅靠正面背诵无法建立抑制边界；必须在学习者建立初步正面印迹后，以盲审方式主动识别并证伪直译诱饵。

#### (2) 精确状态机
- **硬成熟度门控（Mandatory Gate，防 CIE 植入）**：仅当词块满足 $C_i \ge 0.45 \land \text{reps}_i \ge 2 \land t_{\text{age}} \ge 24\text{ h}$（或仿真 $\text{day} - \text{first\_day} \ge 2$）时允许进入 `ASP-Calque`；未达门控强制退回 `L2-P1` 正面巩固！
- **State `C0_BLIND_PRESENT`**：按严格基率 **30% 洁净地道真搭配 + 70% 高拟真 L1 直译伪搭配**呈现（杜绝“无脑全判错”偏差），要求用户选择置信度（或 `G1` 三档跳过筹码）并裁决“地道 / 存在母语直译错误”；
- **State `C1_PINPOINT_REFUTE`**（若判为错误）：用户点击标出具体错配词（如 `open` in `*open the light`）并选择地道替代搭配（`turn on`）与语义限制理由；
- **State `C2_HYPERCORRECTION_MINIMAL_PAIR`**：若高置信（$\kappa \ge 0.75$）误放行直译诱饵，触发超校正对比，呈现“✗ L1 直译陷阱 vs ✓ L2 地道表达”最小对偶；
- **State `C3_MANDATORY_TRUTH_SEAL`（硬性 `+8.0 s` 真理封尾）**：隐藏错误直译串，仅保留地道 L2 搭配要求复述/确认 `8.0 s`；同时对该直译诱饵施加**终身单次曝光锁（Lifetime Single-Exposure Lock）**，防止反复暴露强化错误痕迹。

#### (3) 100% 计费等时成本模型
$$T_{\text{P2}} = t_{\text{read}}(4.5\text{ s}) + t_{\text{judge/refute}}(8.5\text{–}13.5\text{ s}) + t_{\text{truth\_seal}}(8.0\text{ s}) = \mathbf{21.0\text{–}26.0\text{ s}}$$
其中 `+8.0 s` 真理封尾 100% 计费，严禁免税。

#### (4) 适用域与可证伪验收标准
- **适用域**：高 L1 负迁移风险（$a_{\text{L1}} \ge 0.45$）的透明搭配与半透明短语动词（禁止对零 L1 干扰词条浪费高昂 24s 预算）。
- **验收标准 / Kill Criteria (`KC-L2-P2`)**：
  1. D30/D90 **母语直译错误率（`Calque_Err`）** 必须较 `Static-Chunk-FSRS6` 显著下降（D30 $\le -5.0\text{ pp}, p < 0.01$）；
  2. **反作弊负对照硬约束**：未加成熟度门控与真理封尾的 `ASP-Calque-Ungated` 必须在仿真中出现 `Calque_Err` 显著恶化（验证仿真器非循环）；若合法版 `L2-P2` 反而令 `Calque_Err` 高于对照组 $+2.0\text{ pp}$，立即熔断淘汰。

---

### 2.3 `L2-P3 · CMTF-Frame`（构式/搭配语义地图折叠）

#### (1) 科学依据与解决痛点
继承项目一 `CMTF`（Constantinescu 2016; Courellis 2024; Bakermans 2025）与认知语言学意象图式理论（Lakoff / Tyler & Evans 介词空间语义网络），专攻**半透明多义短语动词与核心动词构式**（如 `take/put/get/break` × `up/down/off/out/through`）。学习者死记硬背 `take off` 的 5 个孤立中文释义极易遗忘；`CMTF-Frame` 将其组织为 2D 空间语义流形（X 轴：物理分离/垂直位移；Y 轴：抽象/隐喻域延伸），当遇到跨大陆隐喻义（如“脱衣/起飞 → 事业突然腾飞”）引发 2D 测地撕裂时，通过 3D 物理对折打入**共享拓扑铆钉（$K_{\text{handle}} \le 3$）**，以单次几何折叠压缩多个义项。

#### (2) 精确状态机
- **前置 `Opacity × Structurality` 施密特迟滞门控**：仅当词块属于**结构化搭配族/多义短语动词簇**（簇内共享核心动词或介词 $\ge 3$ 项且透明度 $\omega < 0.70$，图结构度 $S_{\text{ema}} \ge 0.48$ 进 / $\le 0.40$ 退）时开启；**对纯不透明孤立习语（$\omega \ge 0.70$）硬熔断，0 秒空间税**（防止 `-27.4 pp` 空间过载）。
- **State `M0_ANCHOR_PLACE`**：在 2D 构式语义图上将目标短语动词拖拽/锚定至对应“动词核 × 空间介词”象限，实时反馈测地失真 $E_{\text{geo}}$；
- **State `M1_METAPHOR_FOLD`**：注入跨域隐喻义项触发拓扑撕裂警报（$\Delta_{\text{tear}} > \theta_{\text{tear}}$），用户操作 3D 对折并在物理义与隐喻义间打入共享拓扑铆钉（每簇硬锁 $K_{\text{handle}} \le 3$，防过载）；
- **State `M2_FOG_TRANSFER`**：迷雾模式下给出未见过的新隐喻语境（如 `Sales really ___ after the launch`），要求沿折叠后的语义地图完成多跳零样本推理选择。

#### (3) 100% 计费等时成本模型
$$T_{\text{P3}} = t_{\text{map\_orient}}(5.0\text{ s}) + t_{\text{place/fold}}(13.0\text{–}19.0\text{ s}) + t_{\text{fb}}(4.0\text{ s}) = \mathbf{22.0\text{–}28.0\text{ s}}$$

#### (4) 适用域与可证伪验收标准
- **适用域**：半透明多义短语动词（$0.35 \le \omega < 0.70$）及高频轻动词搭配簇（`make/take/give/have`）。严禁用于不透明习语。
- **验收标准 / Kill Criteria (`KC-L2-P3`)**：
  1. 在半透明短语动词子集上，D60/D90 未见隐喻义项迁移率（`Xfer`）须显著高于 `Static-Chunk-FSRS6`（$\ge +6.0\text{ pp}, p < 0.01$）；
  2. 在不透明习语子集上若强制开启 `CMTF-Frame` 必须呈现净负收益（验证门控必要性）；若交互耗时均值 $> 30\text{ s}$ 导致单位小时留存落后基线，则淘汰。

---

### 2.4 `L2-P4 · NMPH-MinimalPair`（最小对比搭配正交排斥）

#### (1) 科学依据与解决痛点
继承项目一 `W3 (PT-SGMR)`（Ritvo et al. 2024 *eLife*; Guo/Wanjia et al. 2025 *Curr. Biol.*）的 NMPH 非单调可塑性定理，专攻**高形似/近义易混搭配对**（如 `make a mistake` vs `do homework`、`put off` vs `put out`、`in time` vs `on time`、`spill the beans` vs `let the cat out of the bag`）。传统外语软件常把易混词/搭配**同屏并排对比**，导致海马 CA3 竞争共激活超过鞍结分岔阈值（$a_j > 0.70, u > u_{\text{SN}}^* = 0.4926$），反而触发 LTP 融合混淆！

#### (2) 精确状态机
- **硬反同屏禁令**：当两词块表面/语义混淆度 $J_{ij}^{\text{sim}} \ge 0.50$ 时，调度器**硬性禁止在同一界面同时呈现**（强制 $a_j \in [0.30, 0.60]$，最优目标 $a_j^* = 0.45$）；
- **State `N0_BLOCKED_FACTORIZE`（初学分块期）**：遵循 Flesch et al. (2023) 慢上下文门控，在初学前 3–4 试次按单一语用场景分块巩固，建立干净表征纯度 $P_c \ge 0.66$；
- **State `N1_LAGGED_BELIEF_REPULSION`（滞后中度共激活排斥）**：待基础回忆达临界表面 $R_0 \ge R_0^*(P_c; J_{\text{sim}}, W)$ 后，以 **滞后 1–2 试次（Lag 1–2）** 交替施测易混对 $(i, j)$，并为两者强制绑定**正交内部语用信念/交际意图框架（$b_{\text{belief}} \ge 0.80 > b_{\text{crit}}=0.40$）**（例如：`make` 锚定“创造新结果/产生物”，`do` 锚定“执行既定动作/任务”；严禁用表面 UI 换色充当区分！）；
- **State `N2_AMORTIZED_REST`**：每完成 $K=6$ 个跨簇正交项后，共享 1 次 **18s 闭眼清醒静息**（100% 计费，单卡均摊 `3.0 s`），巩固海马模式分离并压制 RIF。

#### (3) 100% 计费等时成本模型
$$T_{\text{P4}} = t_{\text{frame\_cue}}(3.0\text{ s}) + t_{\text{retrieve}}(10.0\text{–}14.5\text{ s}) + t_{\text{fb}}(3.0\text{ s}) + t_{\text{rest\_amort}}(0\text{ or }18.0\text{ s per }K=6)$$
单次主动耗时 **`16.0 – 20.5 s`**（外加每 6 题 1 次 18s 计费静息）。

#### (4) 适用域与可证伪验收标准
- **适用域**：全透明度域内所有高易混搭配/短语动词/习语对（$J_{ij}^{\text{sim}} \ge 0.50$）。
- **验收标准 / Kill Criteria (`KC-L2-P4`)**：
  1. 在高易混搭配子集上，D30/D90 混淆误选率与 `Calque_Err` 必须显著低于 `Isolated-Word-FSRS6` 与反作弊负对照 `SameScreen-Confusable-Colloc`（$a_j=0.85$ 同屏并排须在仿真中触发显著融合退化）；
  2. 若内部语用框架切换额外耗时 $> 3.5\text{ s}$ 且未带来辨别率 $d'$ 增益 $\ge +0.25$，立即淘汰。

---

### 2.5 `L2-P5 · Prod-RT-Ladder`（限时反应时阶梯产出训练）

#### (1) 科学依据与解决痛点
结合项目一 Sprint-6 在 `OSF:e28nw SlimStampen 2018`（205,566 试次）中实证的 **`Prior-RT` 全 6/6 指标增益**与二语习得中的输出假说/产出效应（Swain; Nakata; Uchihara），直接攻克 **`L2-04`（接受性–产出性不对称：看得懂说不出）**。传统 SRS 将“看懂 L2 意思”等同于掌握，未对输出提取速度（RT fluency）施压；`Prod-RT-Ladder` 依据卡片当前的 `Prior-RT` 流畅度与 `v4.1` 校准回忆概率 $P_{\text{cal}}$，驱动学习者沿三阶反应时阶梯从识别跃迁至限时自动产出。

#### (2) 精确状态机
设目标自动提取反应时阈值为 $\tau_{\text{auto}}(L_i) = 1.2 + 0.65\,L_i\text{ s}$（例如 3 词块 $\tau_{\text{auto}} = 3.15\text{ s}$），滚动反应时流畅度 $f_{\text{RT}} = \operatorname{clip}(\text{median\_RT} / \text{RT}_t, 0.55, 1.45)$：
- **Tier 1 · `SCAFFOLD_PROD`（初阶，$P_{\text{cal}} < 0.65$ 或首次产出）**：给出 L1 语用提示 + 首字母/词性骨架（如 `r___ a c___`），无严格倒计时焦虑，要求主动键入或口头产出完整词块；
- **Tier 2 · `TIMED_SLOT_PROD`（中阶，$P_{\text{cal}} \ge 0.65$ 且 Tier 1 达标）**：给出新语境句干 + 宽限时间窗（$1.8\,\tau_{\text{auto}}$），要求限时产出核心搭配词块并实时记录 `RT_ms`；
- **Tier 3 · `FLUENCY_AUTO_PROD`（自动化阶，$f_{\text{RT}} \ge 0.95$ 且连对 $\ge 2$）**：纯 L1 交际意图触发 + 严苛自动提取时间窗（$1.2\,\tau_{\text{auto}}$），要求零脚手架限时整块输出；结合 **`W4a` 选择性轻声朗读产出**（严格硬锁会话占比 $p_{\text{tag}} \le 22\% < 25\%$，仅靶向最难水蛭词块，防纯列表坍塌）；
- **超时与疲劳降档**：若单次产出超时（$\text{RT} > 2.2\,\tau_{\text{auto}}$）判定为“非自动化伪掌握”，即使答对也按半步稳定度更新并滞留当前阶梯；若疲劳守卫触发，暂缓 Tier 3 严苛倒计时。

#### (3) 100% 计费等时成本模型
$$T_{\text{P5}}(\text{tier}, L_i) = t_{\text{cue}}(2.5\text{ s}) + t_{\text{prod}}(\text{tier}, L_i) + t_{\text{fb}}(3.0\text{ s}) + 1.5\text{ s}\cdot\mathbb{I}[\text{W4a}]$$
其中 $t_{\text{prod}} \in [6.0, 12.0]\text{ s}$（随阶梯与 $L_i$ 变化），总计 **`11.5 – 19.0 s`**（100% 计费）。

#### (4) 适用域与可证伪验收标准
- **适用域**：全透明度域（透明搭配、半透明短语动词、不透明习语）的巩固与自动化产出阶段。
- **验收标准 / Kill Criteria (`KC-L2-P5`)**：
  1. 在等时 6.0h 预算下，D30/D60/D90 **限时产出率（`R_prod`）** 必须显著高于 `Isolated-Word-FSRS6` 与 `Static-Chunk-FSRS6`（D60/D90 $\ge +8.0\text{ pp}, p < 0.01$），同时 `R_rec` 无退化；
  2. 若因敲击/语音产出时间税过高导致总覆盖词块数崩塌且 D90 单位小时有效产出数低于 `Static-Chunk-FSRS6`，立即下调 Tier 3 占比或淘汰。

---

## 3. `Xiaoyang-L2-Core` 统合路由架构（Opacity × Structurality Gate）

```mermaid
flowchart TD
    Item["输入 L2 词块 (长度 L, 透明度 ω, 易混度 J_sim, L1 竞争 a_L1)"] --> LenGuard{"L2-01 长度守卫<br/>L <= 4?"}
    LenGuard -- "否 (L > 4)" --> Split["自动切分为 L <= 4 子块"] --> OpGate
    LenGuard -- "是" --> OpGate{"Opacity × Structurality Gate<br/>(施密特迟滞门控)"}

    OpGate -- "不透明习语 ω >= 0.70<br/>(启用域隔离 active_deck_cap)" --> OpaqueSplit{"J_sim >= 0.50?"}
    OpaqueSplit -- "非易混" --> W1["W2 无错首学 -> W1 闭合 2-单纯形 (ρ=0.35)"]
    OpaqueSplit -- "高易混" --> P4a["L2-P4 · NMPH-MinimalPair (禁同屏)"]

    OpGate -- "半透明短语动词 0.35 <= ω < 0.70<br/>(无活跃卡上限)" --> SemiSplit{"多义簇且未折叠?"}
    SemiSplit -- "是" --> P3["L2-P3 · CMTF-Frame (K_handle <= 3)"]
    SemiSplit -- "否" --> CoreMix

    OpGate -- "透明搭配 ω < 0.35<br/>(无活跃卡上限)" --> CoreMix{"状态分流"}
    CoreMix -- "a_L1 >= 0.45 & 达成熟门控" --> P2["L2-P2 · ASP-Calque (+8s 真理封尾)"]
    CoreMix -- "J_sim >= 0.50" --> P4b["L2-P4 · NMPH-MinimalPair"]
    CoreMix -- "常规槽位泛化" --> P1["L2-P1 · PSER-Slot (动态变体)"]

    W1 & P4a & P3 & P2 & P4b & P1 --> ProdGate{"R_rec 达标 & R_prod 滞后?"}
    ProdGate -- "是" --> P5["L2-P5 · Prod-RT-Ladder (+ ≤22% W4a)"]
    ProdGate -- "否" --> Sched["v4.1 EB+Platt+PriorRT 双时间尺度排期"]
    P5 --> Sched
```

- **域隔离 `active_deck_cap` 纪律**（继承项目一 Sprint-4 修复教训）：仅在零图式不透明习语域（$\omega \ge 0.70$）启用波次限流 `active_deck_cap`；在透明搭配与半透明短语动词结构域**严禁施加 `active_deck_cap`**，避免提前限流造成 D90 轻微回退。

---

## 4. 给 `@lead-lab` 的标准化仿真接口契约（`L2ActionEvent`）

为保证 `code/l2_sim/bilingual_world.py` 与 `code/experiments/run_l2_benchmark_s1.py` 实现零潜变量泄露与严格等时对比，定义统一事件载荷：

```python
# L2ActionEvent: 每次调度向 BilingualCognitiveWorld 提交的标准化动作（零 Oracle 泄露）
{
    "item_id": "chunk_042",
    "mode": "ISOLATED_FLASHCARD | STATIC_CHUNK | WHOLE_SENTENCE | "
            "L2_P1_PSER_SLOT | L2_P2_ASP_CALQUE | L2_P3_CMTF_FRAME | "
            "L2_P4_NMPH_MINPAIR | L2_P5_PROD_RT_LADDER | L2_W1_SIMPLEX_IDIOM",
    "chunk_len_tokens": 3,              # L in {2,3,4}; >4 触发 L2-01 Cowan WM 超载惩罚
    "slot_erasure_H": 0.55,             # [0, 1] PSER-Slot 擦除熵
    "context_variant_novel": True,      # 是否注入新槽位变体（防 L2-02 僵化死块）
    "calque_lure_exposed": False,       # 是否暴露 L1 直译诱饵（L2-P2）
    "maturity_gated": True,             # False 时触发 ASP-Calque-Ungated 负对照 CIE 惩罚
    "truth_seal_sec": 8.0,              # 强制真理封尾计费时长（100% 计入预算）
    "cmtf_fold_active": False,          # 若在 ω >= 0.70 不透明习语上强开，触发空间过载惩罚
    "competitor_coactivation": 0.45,    # L2-P4: 合法 [0.30, 0.60]; SameScreen 负对照 = 0.85
    "belief_frame_sep": 0.80,           # 内部语用信念分离度（b > 0.40 才触发 NMPH 排斥）
    "is_productive_recall": True,       # 是否执行限时主动产出（驱动 R_prod 与 RT 流畅度）
    "rt_deadline_ratio": 1.2,           # 限时窗口系数（相对自动提取阈值 tau_auto）
    "selective_production_w4a": False,  # W4a 轻声朗读（会话占比 > 25% 触发纯列表坍塌）
    "post_trial_rest_sec": 0.0,         # 清醒静息时长（100% 计入 6.0h 每日预算）
    "total_billed_sec": 18.5,           # 读+敲+反馈+封尾+静息总计费时长
}
```

### 4.1 强制三大反作弊负对照（供 `@lead-lab` 检验仿真器非循环性）
1. **`ASP-Calque-Ungated`**：在 `reps < 2` 未成熟阶段且关闭 `+8s` 真理封尾下暴露 L1 直译诱饵 → 必须导致 `Calque_Err` 显著上升；
2. **`Overlong-Chunk-7tok`**：强制将词块拉长为 `7 tokens` 长句 → 必须触发 `L2-01` Cowan WM 超载与高阅读税双惩罚，D90 `R_rec` / `R_prod` 显著恶化；
3. **`SameScreen-Confusable-Colloc`**：将高易混搭配对设为 `competitor_coactivation = 0.85` 同屏并排对比 → 必须触发 NMPH 融合陷阱，混淆错误率显著上升。

---

## 5. 局限性与待验证边界（Sprint-1 诚实披露）
1. **尚无 L2 交互式真人实证**：本规范中五大范式的等时耗时参数与迁移阈值均为基于文献与项目一先验设定的可计算规格，尚未经真实二语学习者随机对照试验证实；
2. **动态变体与 L1 直译诱饵的自动生成质量风险**：`L2-P1` 的新语境变体与 `L2-P2` 的高拟真 L1 负迁移诱饵在真实产品中依赖 LLM 或语料库生成，存在“语法正确但不地道”的幻觉风险，须与 `@lead-frontier` 的 `L2-C2` 级联双验证器严格耦合；
3. **口头/键入产出的移动端交互摩擦**：`L2-P5` 在通勤等静音场景下可能无法执行 `W4a` 轻声朗读，实际部署需支持无声键入降级并接受产出增益折减。
