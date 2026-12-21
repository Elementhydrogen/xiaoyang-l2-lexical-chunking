# Project #2 · Sprint-3 鬼脑收官方案：三类句法编辑抓虫（`ASP-SyntaxEdit` + 防漏字 `PSER-Slot`）与帕累托双赢 `MUPS-v3`

- **提案部门**：`wild-brain`（跨学科探索组）
- **所属项目**：小样AI研究组 · 项目二《外语词块记忆范式（`Xiaoyang-L2 / LexiChunk`）》· Sprint-3
- **审批流向**：仅提交 `@content-reviewer` 严审（过审后抄送 `@lead-lab`、`@lead-audit` 与 `@coordinator`）
- **严格合规声明（对齐 `XY-L2-AUDIT-2026-001`、`KC-L2-01..07`、`#86` C1–C4 与 `#104` C1–C4）**：
  1. **零仿真器魔改 & 零预言机**：`MUPS-v3` 直接运行在**未修改的** `code/l2_sim/bilingual_world.py` 上，仅读取 `L2PublicObservation` 与公开元数据；`ASP-SyntaxEdit` 与防漏字 `PSER-Slot` 仅消费公开语料先验、闭类功能词表及学习者公开编辑错误统计；
  2. **100% 诚实等时计费**：`MUPS-v3` 严格保留 **`+0.8 s` 新槽位阅读计费税**（直接从 `remaining_sec` 扣减，绝不混入 `post_trial_rest_sec`）；`ASP-SyntaxEdit` 全额计费 **`+8.0 s` 真理封尾**；全局 240 词分母不变；
  3. **零伪科学**：严格禁止 `VARK`、睡眠 TMR、双耳节拍、`W4b`、无门控错句暴露及零洁净对照抓虫。

---

## Part 1：覆盖 `64.3%` 真实漏字（`40.5%`）+ 多字（`23.8%`）错误 — `ASP-SyntaxEdit` 与防漏字 `PSER-Slot`

### 1.1 实证动机（`data/theory__l2_empirical_calibration.json`, `audit_4_lang8_hsk_error_patterns`）
在真实人类 L2 改错语料 `hf_lang8_hsk_valid.tsv`（`2,467` 句对、`9,609` 次原子编辑）中：
- **漏字（`insert_omission`）**：**`40.50%`**（`3,892` 次，如缺失介词/小品词/情态词/冠词：`*depend it` → `depend on it`、`*listen music` → `listen to music`）；
- **替换（`replace`）**：**`34.92%`**（`3,355` 次，即 Sprint-1/2 覆盖的母语直译替换：`*do a decision` → `make a decision`）；
- **多字冗余（`delete_redundancy`）**：**`23.81%`**（`2,288` 次，如母语迁入多余介词/虚词：`*discuss about the plan` → `discuss the plan`、`*marry with him` → `marry him`）；
- **语序互换（`order_swap`）**：`0.77%`（`74` 次）；且 **`96.73%`** 的真实编辑跨度 **`<= 4`** 个字/词元（中位 `1.0`、均值 `1.71`），完全落在 Cowan 2–4 词块窗内。

Sprint-1/2 的 `ASP-Calque` 仅针对 `34.92%` 替换类错误，标准 `PSER-Slot` 仅擦除实词槽位而把介词/小品词明文保留在提示中，导致占比高达 **`64.31%`** 的漏字与多字错误缺乏靶向干预。

### 1.2 机制 1A：`ASP-SyntaxEdit`（成熟度门控四分类抓虫 + 自适应配比 + `+8s` 计费真理封尾）

#### (1) 严格零预言机准入门控（继承 `#86` C4 与 `#104` C3）
仅当词项满足以下全部公开条件时解锁 `ASP-SyntaxEdit`：
- **下界成熟门控**：`reps >= 2`、`stability >= 1.4`（离线应用 `s_slow >= 2.2`）、`last_recalled_rec == True`、`dt_since_last >= 0.85 d`；
- **上界过脆防线（`#104` C3）**：公开错误率估计 `d_err <= 0.70`（对极度不稳的顽固错误项先退回无诱饵 `PSER-Slot` / `NMPH`，防止诱饵反噬）；
- **单诱饵终身唯一暴露锁**：任意一条特定错误诱饵字符串终身最多展示 `1` 次。

#### (2) `>= 30%` 洁净母语对照 + 狄利克雷–多项式三类编辑自适应配比
每次合法 `ASP-SyntaxEdit` 试次从四分类 $y \in \{\text{CLEAN}, \text{OMIT}, \text{REDUND}, \text{SUBST}\}$ 抽样，**硬锁定洁净母语对照占比 $p_{\text{CLEAN}} = 0.30$**（严守 `KC-L2-04` 防过度警觉/误报率失控）：
- 令 `Lang8-HSK` 归一化三类局部编辑先验（覆盖 `99.23%` 局部编辑）为：
  $$\boldsymbol{\pi}_0 = (\pi_{\text{OMIT}},\, \pi_{\text{REDUND}},\, \pi_{\text{SUBST}}) = (0.408,\; 0.240,\; 0.352).$$
- 严格基于学习者公开主动产出与标准答案的词元级 Levenshtein 对齐，在线累计三类真实错误计数 $(n_{\text{OMIT}}, n_{\text{REDUND}}, n_{\text{SUBST}})$（漏词 $\to$ `OMIT`，多词 $\to$ `REDUND`，错词 $\to$ `SUBST`），按先验伪计数 $\alpha_0 = 10$ 计算后验诱饵配比：
  $$p_k^{\text{lure}} = (1 - p_{\text{CLEAN}})\cdot\frac{\alpha_0\,\pi_{0, k} + n_k}{\alpha_0 + \sum_{j} n_j}, \qquad k \in \{\text{OMIT}, \text{REDUND}, \text{SUBST}\}.$$
  冷启动（$n_k = 0$）精确分布为：**`30.0%` 洁净母语对照**、**`28.6%` 漏字诱饵**、**`24.6%` 直译替换诱饵**、**`16.8%` 多字冗余诱饵**；随着学习者暴露特定短板（如反复漏介词），系统自动向该类错误倾斜而不突破 `>= 30%` 洁净防线。

#### (3) 两步诊断修复与全额计费 `+8.0 s` 真理封尾（Truth Seal）
- **Step 1（分类 + 最小原子编辑，`14.5–18.0 s` 计费）**：学习者判定 `{地道无误 | 漏词需补 | 多词需删 | 搭配错词需换}` 并直接执行 1-token 编辑（严禁被动四选一猜测）；
- **Step 2（强制 `+8.0 s` 计费真理封尾）**：凡涉及错误诱饵试次（不论是否抓出），立刻划除并隐藏错误字符串，强制学习者完整键入/产出一次无污染的标准地道词块（全额计入 **`+8.0 s`** 预算），以主动提取重写情景记忆，阻断 Sprint-1 定理 3 证明的“熟悉度衰减慢于来源记忆 `31.4×`”导致的错误固化。
- **诚实计费总额**：洁净对照试次 `14.5 s`；诱饵试次 `22.5–26.0 s`（含 `+8.0 s` 真理封尾）。

### 1.3 机制 1B：防漏字 `PSER-Slot`（`PSER-FuncSlot`：功能词边界擦除 + 零诱饵 `[∅]` 空槽探针）
在词项尚未成熟（`reps < 2`）前，通过**零错误诱饵暴露**的渐进槽位擦除提前拦截漏字（`40.5%`）与多字（`23.8%`）错误：
- 利用公开闭类功能词/介词/小品词表，将每条 `2–4` 词块划分为实词槽 $\mathcal{S}_{\text{cont}}$ 与必选功能词/小品词槽 $\mathcal{S}_{\text{func}}$（零预言机）；
- **三阶防漏字擦除梯**：
  1. **Tier 1（`reps = 1`）**：擦除实词搭配核，保留功能词锚点（如 `___ a decision`、`put up ___` 给语义提示），确保初学不超载（`L <= 4`）；
  2. **Tier 2（`reps = 2`）**：**功能词边界专项擦除 + 零诱饵空槽探针 `[∅]`**：
     - 对含必选介词/小品词/冠词的词块，专项擦除 $\mathcal{S}_{\text{func}}$（如 `depend [__] the data`、`make [__] decision`、`look forward [__] seeing`），强制大脑主动提取高频易漏虚词；
     - 对母语易多加介词的及物动词词块（如 `discuss the plan` / `marry him` / `enter the room`），插入**零诱饵空槽探针** `discuss [___ / ∅] the plan`，要求学习者主动选择空槽 `∅`（全程不展示 `*discuss about`，零污染阻断 `23.8%` 多字冗余！）；
  3. **Tier 3（`reps >= 3`）**：在新语境帧下整块完形产出（全额计入 `+0.8 s` 新槽位阅读税），同步校验实词 + 功能词完整输出。

---

## Part 2：消除 `Xiaoyang-L2-v2` 产出–迁移帕累托权衡 — 帕累托双赢 `MUPS-v3`

### 2.1 Sprint-2 权衡根因精确诊断（`run_l2_benchmark_s2.py` & `data/lab__l2_benchmark_s2.json`）
在 Sprint-2（`M = 15`，严格 `6.0h`，`+0.8s` 新槽位计费税）中，`Xiaoyang-L2-v2` 成功将 `D60 R_prod` 由 Sprint-1 `Core` 的 `9.81%` 拉升至 **`16.74%`**（`D90 R_prod: 2.37% → 2.75%`，逼近 `3.98%` 冻结物理天花板），但出现**两处可修复的帕累托回撤**：
1. **静态权重在 Rep 1 即饿死 `L2-P1-PSER-Slot`（导致 `D30 Xfer` 从 `70.10%` 跌至 `56.65%`）**：
   检查 `run_l2_benchmark_s2.py` L261–320：在 `reps == 1`、`unique_slots == 1`（最大迁移赤字 $d_{\text{flex}} = 1.0, d_{\text{prod}} \approx 0.90, d_{\text{rec}} \approx 0.25, d_{\text{calq}} \approx 0.30$）时：
   - `L2-P1-PSER-Slot`（`15.0 s`）得分：$u / 15.0 = 0.497 / 15.0 = \mathbf{0.0331/\text{s}}$；
   - `L2-P5-Prod-RT-Ladder`（`14.5 + 0.8 = 15.3 s`）得分：$u / 15.3 = 0.518 / 15.3 = \mathbf{0.0339/\text{s} > 0.0331/\text{s}}$！
   因此 `v2` 几乎**从未调用过一次 `L2-P1-PSER-Slot`**（每次 `PSER-Slot` 提供 `+0.22 slot_flex` 与 `-0.12 rigidity`，是 `P5` 的 `2.2×` 与 `3.0×`），造成可组合词块在 Day 30 时 `slot_flex` 仅停留在 `~0.55` 而非 `~0.95`！
2. **过紧的活跃卡组上限 + 过早 Day-24 冻结留下未学词项（拖累 D30 `R_prod / Xfer / Calque_Err`）**：
   `v2` 设 `C_comp=72, C_idiom=24` 且要求 `fluent_streak >= 2` 才释放引入名额，叠加 `Day 24`（`T_train - 6`）冻结新词，导致约 `15–20` 个词项在 Day 24 前根本未被引入（未学词 `R_prod ≈ 1.5%`, `Xfer ≈ 0.5%`, `Calque_Err ≈ 65%`），将 `D30 Calque_Err` 从 `MUPS-Only` 的 `10.70%` 拉劣至 `16.18%`，同时进一步压低 `D30 Xfer`！

### 2.2 帕累托双赢 `MUPS-v3` 数学规格（严格 `+0.8s` 新槽位税，零修改 `bilingual_world.py`）

保留 Sprint-2 全部已验证合规机制（4D 公开赤字向量 $\mathbf{d}_i(t)$、C1 `+0.8s` 直接扣减 `remaining_sec`、C2 `a = 0.45 <= 0.60`、C3 `0.42 <= d_calq <= 0.70`、`Prod-FSRS` 间隔门控、域隔离习语流控），做**三项正交升级**：

#### 升级 1 — 阶段切换动态权重（Phase-Switched Deficit Weights）
将静态权重 $\mathbf{w}$ 升级为随**公开槽位覆盖进度 $u_i$ 与课程阶段进度 $\phi_t = \text{day} / T_{\text{train}}$** 切换的双相权重：
- **Phase I（槽位泛化与构式解锁期）**：对可组合词块（`chunk_type != opaque_idiom`），当 `u_i < 3` **且** `day < t_switch`（其中相变日 $t_{\text{switch}} = \lfloor 0.60\,T_{\text{train}}\rfloor = 18$）：
  $$\mathbf{w}_{\text{early, comp}} = (w_{\text{rec}}, w_{\text{prod}}, w_{\text{flex}}, w_{\text{calq}}) = (0.14,\; 0.24,\; \mathbf{0.44},\; 0.18).$$
  **精确解析验算**：在 Rep 1（$u_i = 1, d_{\text{flex}} = 1.0, d_{\text{prod}} = 0.90$）处，`L2-P1-PSER-Slot` 单位秒得分 **`0.0403 / s`** 严格胜出 `L2-P5`（`0.0299 / s`），确保每条可组合词块在前期稳定获得 **`2–3` 次 `L2-P1-PSER-Slot`**（将 `slot_flex` 迅速推升至 `>= 0.72` 并清零 `rigidity`）；对不透明习语（`opaque_idiom`），因内部槽位不可拆，直接采用产出+防错配权重 $\mathbf{w}_{\text{early, idiom}} = (0.16, 0.42, 0.10, \mathbf{0.32})$。
- **Phase II（集中产出与抗错配巩固期）**：一旦可组合词块满足 **`u_i >= 3`** 或进入后期 **`day >= t_switch`**，权重自动切换为：
  $$\mathbf{w}_{\text{late}} = (0.16,\; \mathbf{0.48},\; 0.12,\; \mathbf{0.24}).$$
  此时 `L2-P5-Prod-RT-Ladder`（保留 `+0.8 s` 新槽位税与 `slot_variant_id` 递增，将 `slot_flex` 从 `0.72` 继续推向 `0.95+`！）与 `L2-P4-NMPH-MinimalPair`（当 $d_{\text{calq}} \ge 0.35$ 时自动介入压低 `Calque_Err`）接管中后期 100% 复习，集中将 $(c_{\text{rec}}, c_{\text{prod}})$ 推近结课饱和区！
- **平滑过渡消融备选（供 `@lead-theory` 与 `@lead-lab` 对比）**：亦可检验连续 Sigmoid 过渡 $w_{\text{flex}}(t) = 0.12 + 0.32\,\sigma((t_{\text{switch}} - t)/2.5)\,\mathbf{1}[u_i < 3]$ 与硬相变的一致性。

#### 升级 2 — 全覆盖校准的域隔离流控（消除未学词拖累）
保持域隔离（防止不透明习语挤占构式域），但校准容量门槛以确保 **Day 25 前实现 240 词 100% 引入覆盖**：
- 域隔离未流利上限调整为 **`C_comp = 108`、`C_idiom = 36`**（各占对应域的 `60%`）；
- **流利释槽判据解耦**：新词引入名额在词项完成 `reps >= 2 and last_recalled_prod and (not last_calque_err)`（单次无错配产出通过）时即释放一个入队槽位，而 `Prod-FSRS` 的间隔门控（未流利 `0.55×`、慢通过 `1.25×`）继续独立约束该词项自身的短间隔巩固——兼顾“240 词全覆盖不漏词”与“高频流利度强化”！

#### 升级 3 — 精准 4 天停学前强化窗（`Days 26–30`, `T_train - 4`）
将新词冻结窗由 `6` 天（`Days 24–30`）收紧为 **`4` 天（`Days 26–30`）**：
- `Days 1–25` 保障全部 240 词完成引入并获 $\ge 3$ 次间隔巩固；
- `Days 26–30` 冻结新词（`new_per_day = 0`）并按 `-(t_days - last_review) - 3.0 * coupled_d90_risk` 全面刷新，以 Phase-II 权重 $\mathbf{w}_{\text{late}}$ 在结课前 4 天内把绝大多数词项重新刷至高位，压缩实际停学断层至 `60–64 d`！

---

## Part 3：可证伪验收标准、强制负对照与淘汰红线（供 `@lead-lab` 与 `@lead-theory` Sprint-3 实现）

### 3.1 `MUPS-v3`（`Xiaoyang-L2-v3`, `run_l2_benchmark_s3.py`, `M = 15`, 严格 `6.0h` & `+0.8s` 新槽位税）
- **核心帕累托双赢验收（`KC-S3-1`）**：
  1. **同时守住迁移与中长期产出**：**`D30 Xfer >= 68.0%`**（较 `v2` 的 `56.65%` 挽回 `>= +11.3 pp`，持平/逼近 `Core` 的 `70.10%`）**且 `D60 R_prod >= 15.5%`**（较 `Core` 的 `9.81%` 提升 `>= +5.7 pp`，较 `L2-P5` 的 `12.68%` 提升 `>= +2.8 pp`）；
  2. **同步改善 D30 产出、错配与 D60/D90 迁移**：`D30 R_prod >= 81.0%`、`D30 Calque_Err <= 13.5%`（较 `v2` `16.18%` 显著下降）、`D60 Xfer >= 18.5%`、`D90 R_prod >= 2.65%`（paired Wilcoxon vs `Core` & `Static-Chunk` $p < 0.01$）、`D90 Xfer >= 6.0%`；
  3. **覆盖率诚实核查**：报告 Day 30 实际已引入词项数（目标 `240/240 = 100%`），严禁靠未学词隐藏或减税达标；
  4. **强制消融对照**：同表对比 `Xiaoyang-L2-v3 (+0.8sTax)` vs `Xiaoyang-L2-v2 (+0.8sTax)` vs `Xiaoyang-L2-Core (S1)` vs `Static-Chunk` vs `Isolated-Word` vs `MUPS-v3-FixedWeights-Only`（仅改流控不改阶段权重），证实阶段切换权重是 `Xfer` 回升的因果主因；
  5. **Kill Criterion**：若保留 `+0.8s` 新槽位税下无法同时达成 `D30 Xfer >= 68.0%` 与 `D60 R_prod >= 15.5%`，则诚实报告测得的帕累托前沿坐标 $(X_{\text{D30}}, P_{\text{D60}})$ 并调整 `t_switch` 敏感性扫描（`t_switch ∈ {12, 15, 18, 21}`），严禁调高上限掩盖权衡。

### 3.2 `ASP-SyntaxEdit` & 防漏字 `PSER-Slot`（`verify_l2_pareto_and_syntax_edit.py` & `demo/lexichunk_l2_app.html v3.0`）
- **理论数值验证（`KC-S3-2`）**：
  1. 在 `Lang8-HSK` 实测错误分布（漏字 `40.5%` / 多字 `23.8%` / 替换 `34.9%`）下，对比 **三类均衡 `ASP-SyntaxEdit`** vs **仅替换 `ASP-Calque`**：加权总错误率压降须显著更大（`>= +35%` 相对总错误削减），且保留 `>= 30%` 洁净对照下的洁净误报率（False Alarm Rate）须控制在 `<= 10%`；
  2. **强制负对照**：
     - **`0%-Clean-Control`（去掉洁净对照）**：须复现洁净母语表达误报率飙升（过度警觉陷阱），验证 `>= 30%` 洁净对照的因果必要性；
     - **`Ungated-SyntaxEdit`（`reps=0` 无门控直接暴露漏字/多字错句）**：须复现熟悉度污染导致的错误率恶化，验证成熟度门控 + `+8s` 真理封尾的必要性。
