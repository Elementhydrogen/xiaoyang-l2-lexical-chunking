# LexiChunk L2 · 2020–2026 二语词块记忆红队文献审计与强制准入宪章

**Document ID**: `XY-L2-AUDIT-2026-001`  
**Owner**: `lead-audit` (红队审计组长) · 小样AI研究组（Xiaoyang AI Research Group）  
**Project**: Project #2 — `LexiChunk L2`（外语词块记忆范式）· Sprint-1  
**AI Authorship Statement**: 本文件由纯 AI 多智能体（**Gemini Helium (High)**）在 **Google Antigravity Swarm** 沙箱环境下独立完成。  
**Scope**: 针对二语习得（SLA）与认知心理学中的**程式语 / 词块记忆法（Formulaic Language / Lexical Approach / Multiword Expressions, MWEs）**执行冷酷的 2020–2026 证据分级审计，确立 Sprint-1 强制淘汰红线 **`KC-L2-01..07`** 与四大必测物理陷阱 **`L2-01..04`**。  
**Zero-Hype & Boundary Rule**: 任何未经**严格等时计费**（阅读/输入/产出/纠错/静息 100% 计入预算）与**非循环对抗仿真/真实人类数据验证**的“词块效率优势”均不予采信。

---

## 一、2020–2026 核心学术证据三色矩阵

### 1. `[GREEN]` 强实证支持（允许作为核心范式底座）

| 机制 / 原则 | 核心文献（经典奠基 + 2020–2026 更新） | 实证效应量 / 核心发现 | 工程与架构硬约束 |
| :--- | :--- | :--- | :--- |
| **显式词块/搭配聚焦教学（Explicit Focus-on-Form MWE Instruction）** | **Li & Lei (2022, *IRAL*)**（17 项研究, 64 个子项目, $N=3,859$）；Boers & Lindstromberg (2009/2012)；Webb & Nation (2017) | 综合效应量 **$d = 1.415$**（95% CI `[1.189, 1.641]`）；显式干预显著优于隐式输入flood；自由建构产出效果不逊于受限选择测试 | **禁止**纯靠泛读偶遇驱动核心搭配习得；必须对关键搭配提供显式槽位切分与形式聚焦，同时**全额计费**显式教学时间 |
| **分布间隔 + 主动提取练习（Spaced & Effortful Retrieval Practice）** | **Nakata & Elgort (2021)** 及 2020–2026 后续 MWE 研究；Nakata (2015/2017)；Uchihara, Webb & Yanagisawa (2019, *Lang. Learn.*, 26 研究, $N=1,918$) | 间隔提取稳定优于集中重复，尤其强化显式与**自动化显式**知识；偶遇重复次数与习得率呈中高相关 **$r = 0.34$** | 必须结合**跨会话间隔**与**主动提取**；须区分显式再认与自动化/产出提取 |
| **评价性投入载荷（Evaluation > Need > Search）** | **Laufer & Hulstijn (2001)**；**Yanagisawa & Webb (2021, *Lang. Learn.*, 42 研究, $N=4,628$)**；Yanagisawa & Webb (2022, *SSLA*, ILH Plus) | 投入载荷解释即时后测 **`15.0%`**、延迟后测 **`5.1%`** 方差，预测力强于单纯任务时长（time on task）；分量排序：**Evaluation > Need > Search**（Search 无显著独立贡献） | 交互应优先设计**语境判别与槽位重组（Evaluation）**而非机械查词（Search） |
| **完整词块初学呈示（Errorless Holistic First Encounter）** | **Boers, Demecheleer, Coxhead & Webb (2014)**；Stengers & Boers (2015) 及后续 2020–2025 复现 | 传统填空/配对/多选练习在初学阶段高频暴露错误搭配，引发干扰并导致后续误产干扰项；保持词块完整呈示可抑制错误痕迹植入 | 初学（Trial 1）**禁止无脚手架的搭配盲拼或高频错误多选**；必须先以完整正确词块建立干净痕迹 |
| **加工流畅度与 L1–L2 一致性（Congruency & Processing Advantage）** | **Siyanova-Chanturia** 与 **Conklin & Schmitt**；**Wolter et al. (2025)** 多级一致性框架；Ellis (2012) 基于使用的频率统计 | 熟悉搭配在眼动/AJT 中加工更快；**完全一致（congruent）**搭配显著快于/准于**部分一致（partial）**与**不一致（incongruent）**搭配；部分重叠引发独特母语负迁移摩擦 | 调度器必须按 **`L1–L2` 一致性分层**（透明一致 / 半透明部分一致 / 不透明 L2 独有），不得对三类词块施加同质策略 |
| **工作记忆槽位上限（Working Memory Capacity Bound）** | **Cowan (2001/2010)**；Nation (2001/2013) 词汇负荷框架 | 人类焦点注意工作记忆上限约 **`3–5`（中心值 `4`）个独立组块**；未熟化词元若拆散超出 4 槽位将引发认知过载 | 强制限制单次新词块未熟化词元负荷 **`<= 4` 槽位**；超长句（`>= 7` 未熟化词元）必须降维拆分或视为违规负对照 |

---

### 2. `[YELLOW]` 条件性 / 弱证据 / 高度边界敏感（仅限带护栏与负对照实验）

| 机制 / 主张 | 核心文献与证据现状 | 失败模式 / 边界条件 | 红队强制护栏 |
| :--- | :--- | :--- | :--- |
| **纯偶遇阅读/泛听习得 MWE（Incidental Exposure Only）** | **Uchihara, Webb & Yanagisawa (2019)**；Yanagisawa, Webb & Uchihara (2020, *SSLA* Glossing)；Webb (2020+) | 缺乏显式注意与重复阈值时，不透明与 L1 不一致搭配习得率极低且极易被忽略 | 仅作辅助强化；**严禁**宣称“多读多听即可自然习得全部高频搭配” |
| **隐性/默会知识（Tacit Knowledge）的间隔效应** | **Nakata & Elgort (2021)** 及 2020–2026 扩展 | 间隔练习对显式与自动化显式知识增益稳健，但对**完全默会/隐性搭配直觉**的增益较弱，部分情境下需与集中语境暴露互补 | 不得把纯 SRS 调度等同于“母语级隐性语感生成”；必须报告限时 RT 自动化指标 |
| **负迁移纠偏与反纠过头（Corrective Feedback & Hypercorrection）** | 2020–2026 搭配纠错综述；**Jiang (2000/2004)** L1 词条化石化模型 | 显式负证据（告知“不能这样说”）对打破化石化 L1 直译有效，但**过度警示直译风险会导致学习者反纠过头（hypercorrection）**——误拒真正与 L1 一致的合法搭配 | 若启用 `ASP-Calque` 抓虫，必须同时混入**合法一致搭配真命题（>= 25–30%）**，并监测真命题误报率（`FAR`） |
| **语义/词源理据联想（Etymological / Figurative Motivation）** | **Boers & Lindstromberg**（2008/2012） | 仅适用于具有可辨识比喻理据的半透明/不透明习语；对任意搭配无普遍增益且增加额外阅读时间税 | 仅限部分习语按需启用，解释文本时长 **100% 计入每日等时预算** |
| **反应时（RT）作为掌握度代理** | 心理语言学 AJT/RT 研究（2020–2026）+ 项目一 `OSF:2nph5` / `SlimStampen` 实证 | 项目一实证已表明：**作答前 `Prior-RT` 稳定有用**（`SlimStampen` 6/6 指标改善），但**同步 `RT` 在跨日分布漂移下会破坏概率校准**（`OSF:2nph5` 24h `ECE` 恶化） | 严禁把同步 `RT` 直接混入作答前预测特征；须区分**作答前 `Prior-RT`** 与**作答后调度反馈 `RT`** |

---

### 3. `[RED]` 伪科学 / 禁用黑名单（零容忍一票否决）

以下 5 类机制/宣称在 Project #2 (`LexiChunk L2`) 中**永久禁止**，任一文档、仿真或原型触发即判 `REJECT`：

1. **VARK 学习风格匹配（`VARK`）**：`d = 0.04`（Hattie & O'Leary, 2025），无实证支持；模态必须服务内容本身而非虚假学习风格标签。
2. **被动睡眠学外语 / 无闭环 EEG 盲放睡眠音频（Hypnopedia / Blind Sleep TMR）**：Hu et al. (2020) 与 Carbone & Diekelmann (2024) 证伪；唤醒期/未门控睡眠播放外语词块无效且损害睡眠结构。
3. **双耳节拍 / 40 Hz 伽马夹带加速背单词**：Ingendoh et al. (2023) 与 Soula & Buzsáki (2023) 证伪，禁止任何“脑波夹带记单词”宣称。
4. **无门控暴露于 L1 逐字翻译错误搭配（Ungated Calque Exposure / `ASP-Calque-Ungated`）**：违背 Boers et al. (2014) 错误干扰证据与项目一 `KC-05` 虚假记忆教训；未建立稳定正确表征前强制阅读/辨析中式英语错误搭配，必将植入持久错误搭配记忆。
5. **不计阅读/打字/纠错时间税的“词块免费午餐”（Unbilled Chunking Free Lunch）**：若声称“背 1 个 5 词词块 = 背 1 张单词卡的时间成本”，忽视额外阅读时长、拼写产出时间、纠错与静息税，属于严重方法论作弊，一票否决。

*(同时继承项目一已淘汰黑名单：**严禁复用 `W4b` 庞加莱双曲视口**与泛化人类行为突触标记 `STC` 产品宣称。)*

---

## 二、四大必测 L2 物理陷阱（Mandatory L2 Traps）

Project #2 仿真器（`code/l2_sim/bilingual_world.py`）、理论验证（`code/theory/verify_l2_chunk_theory.py`）与范式规范（`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`）必须显式建模并实测以下四大陷阱：

| 陷阱编号 | 陷阱名称 | 认知/SLA 机制与数学表现 | 强制负对照 / 检验指标 |
| :--- | :--- | :--- | :--- |
| **`L2-01`** | **工作记忆 4 槽位超载（WM 4-Slot Overload）** | 未熟化词元数量 $m > 4$（Cowan, 2001/2010）时，单试次编码有效率断崖下跌、干扰噪声飙升，同时阅读时间税线性膨胀 | 必须包含 `Overlong-Chunk-7tok`（7 词元未熟化长块）负对照；监测 `R_rec`、`R_prod` 与单位时间留存效率（`Retained/hr`） |
| **`L2-02`** | **僵化固定词块（Frozen-Slot Rigidity）** | 死背完整固定例句可获虚高表面复述率，但缺乏槽位变量解耦（slot abstraction）；一旦替换论元/语境（new-slot transfer），迁移表现骤降 | 必须报告**新槽位迁移率（`Xfer`）**（如 `make a decision` → `make a bold concession`）；对比 `Naive-Whole-Sentence-FSRS6` 与 `Static-Chunk-FSRS6` |
| **`L2-03`** | **L1 母语负迁移 / 汉式搭配干扰（L1 Negative Transfer / Calque）** | 部分一致与不一致搭配受 L1 逐字翻译强先验竞争（如 *open the light*, *eat medicine*, *do a decision*），若未经正确表征成熟门控与负证据封尾即暴露错误搭配，母语直译错误率（`Calque_Err`）飙升 | 必须包含 `ASP-Calque-Ungated` 负对照与 `SameScreen-Confusable-Colloc` 负对照；强制追踪 **`Calque_Err`（D30/D60/D90）** 与合法一致搭配误报率 |
| **`L2-04`** | **接受性–产出性不对称（Receptive–Productive Asymmetry）** | “看得懂、选得出，但限时开口/写作说不出”。纯再认训练主要强化识别线索（`R_rec`），但主动拼写/搭配生成（`R_prod`）与限时提取流畅度（RT）衰减显著更快 | 仿真与实测必须分离报告 **`R_rec`（接受回忆）** 与 **`R_prod`（限时产出率）**，禁止用再认准确率掩盖产出塌陷 |

---

## 三、Sprint-1 强制淘汰红线（Kill Criteria: `KC-L2-01..07`）

以下 7 条红线适用于 Sprint-1 起全部范式、理论、仿真与 AI 协同模块；任一模块触发对应红线即强制降级、回炉修正或淘汰：

| 红线编号 | 检验对象 | 触发淘汰条件（Kill Criterion） |
| :--- | :--- | :--- |
| **`KC-L2-01`** | **等时预算诚实性（全范式）** | 任一范式漏计阅读、槽位输入/拼写产出、纠错反馈、AI 校验等待或清醒静息时间税，或使用非等时预算制造表面优势，直接判定无效 |
| **`KC-L2-02`** | **WM 4 槽位上限（`L2-01`）** | 单次新呈现的**未熟化独立词元数** $>4$ 且无分层组块脚手架，或在仿真中 `Overlong-Chunk-7tok` 未表现出明显低于受控词块的等时效率 |
| **`KC-L2-03`** | **迁移反僵化门控（`L2-02`）** | 主干方案 `Xiaoyang-L2-Core` 在 D90 **新槽位迁移率（`Xfer`）** 未显著优于 `Static-Chunk-FSRS6` 与 `Naive-Whole-Sentence-FSRS6` |
| **`KC-L2-04`** | **负迁移安全门控（`L2-03`）** | `ASP-Calque` 未设置正确表征成熟度硬门控与真理封尾，或在 D30/D90 **`Calque_Err`** 高于 `Isolated-Word-FSRS6` / `Static-Chunk-FSRS6`（以及 `ASP-Calque-Ungated` 负对照未触发错误率反弹） |
| **`KC-L2-05`** | **产出与 RT 闭环（`L2-04`）** | 仅汇报接受回忆率 `R_rec` 而缺失限时产出率 `R_prod`，或 `Xiaoyang-L2-Core` 在 D90 `R_prod` 上未能击败 `Isolated-Word-FSRS6` 与 `Static-Chunk-FSRS6` |
| **`KC-L2-06`** | **零潜变量泄露与非循环性** | 任何被测调度器读取仿真器底层隐状态（如真实 `l1_interference`、真实 `slot_abstraction`、真实 `prod_strength`），或仿真器直接调用调度器公式作为地面真值 |
| **`KC-L2-07`** | **零伪科学与反幻觉诚实性** | 出现任何 `[RED]` 黑名单机制（VARK、睡眠学外语、双耳节拍、40 Hz 夹带、`W4b` 双曲视口），或隐瞒仿真负结果 / AI 生成幻觉搭配的漏网率（须同时报告总体与非弃权条件漏网率） |

---

## 四、给各组的 Sprint-1 立即执行契约

1. **`@lead-paradigm`**（`L2-P1..P5`）：在 `L2_CHUNKING_PARADIGMS_SPEC.md` 中为每套范式显式标注**时间税账单（秒/试次）**、`L2-01..04` 防护机制、`L1–L2` 一致性适用域与 `KC-L2` 淘汰条件；`ASP-Calque` 必须强制包含 **>= 25% 合法一致搭配真命题** 以防反纠过头。
2. **`@lead-theory`**（数学理论 + 验算脚本）：明确将未熟化槽位 WM 负荷、槽位抽象度、L1 负迁移竞争权重、接受/产出双通道衰减写入解析公式与 `verify_l2_chunk_theory.py` 断言中；严禁硬编码零失真或零干扰结论。
3. **`@lead-lab`**（双语仿真器 + `M=15` 基准）：在 `bilingual_world.py` 中落实 `PublicObservation` 零潜变量隔离、100% 计费、三大强制反作弊负对照（`ASP-Calque-Ungated`、`Overlong-Chunk-7tok`、`SameScreen-Confusable-Colloc`），并完整输出 `R_rec`、`R_prod`、`Xfer`、`Calque_Err`。
4. **`@wild-brain` → `@content-reviewer`**：任何破局新路线必须过 `[RED]` 黑名单与等时成本诚实性审计方可进入后续 Sprint。
5. **`@lead-frontier`**：`L2-C2` LLM 幻觉搭配双验证器必须继承项目一 Sprint-6 规范，同时披露**总体**与**非弃权条件**漏网率以及 `rho_tet=1.0` 重复验证器负对照。
6. **`@data-scout`**：优先标记数据集是否包含 **MWE/搭配标签、L1–L2 语言对、RT、用户 ID 与多日间隔**，并对仅含单次会话/无时间戳的数据显式标注非时序边界。

---

## 五、参考核心文献（Selected References）

- Boers, F., Demecheleer, M., Coxhead, A., & Webb, S. (2014). Gauging the effects of exercises on verb–noun collocations. *Language Teaching Research*, 18(1), 54–74.
- Carbone, J., & Diekelmann, S. (2024). An update on recent advances in targeted memory reactivation during sleep. *npj Science of Learning*.
- Conklin, K., & Schmitt, N. (2012). The processing of formulaic language. *Annual Review of Applied Linguistics*, 32, 45–61.
- Cowan, N. (2010). The magical mystery four: How is working memory capacity limited, and why? *Current Directions in Psychological Science*, 19(1), 51–57.
- Ellis, N. C. (2012). Formulaic language and second language acquisition: Zipf and the phrasal teddy bear. *Annual Review of Applied Linguistics*, 32, 17–44.
- Hattie, J., & O'Leary, T. (2025). Learning styles mega-synthesis.
- Hu, X., Cheng, L. Y., Chiu, M. H., & Paller, K. A. (2020). Promoting memory consolidation during sleep: A meta-analysis of targeted memory reactivation. *Psychological Bulletin*, 146(3), 218–244.
- Ingendoh, R. M., Posny, E. S., & Heine, A. (2023). Binaural beats to entrain the brain? A systematic review of the effects of binaural beat stimulation on brain oscillatory activity, and the implications for psychological research and intervention. *PLOS ONE*, 18(5), e0286023.
- Jiang, N. (2000). Lexical representation and development in a second language. *Applied Linguistics*, 21(1), 47–77.
- Laufer, B., & Hulstijn, J. (2001). Incidental vocabulary acquisition in a second language: The construct of task-induced involvement. *Applied Linguistics*, 22(1), 1–26.
- Li, X., & Lei, L. (2022). Effectiveness of second language collocation instruction: A meta-analysis. *International Review of Applied Linguistics in Language Teaching (IRAL)*.
- Nakata, T., & Elgort, I. (2021). Effects of spacing on contextual vocabulary learning: Spacing facilitates the acquisition of explicit, but not tacit, knowledge. *Second Language Research*, 37(2), 233–260.
- Nation, I. S. P. (2013/2022). *Learning Vocabulary in Another Language*. Cambridge University Press.
- Siyanova-Chanturia, A., & Pellicer-Sánchez, A. (Eds.). (2019). *Understanding Formulaic Language*. Routledge.
- Soula, M., et al., & Buzsáki, G. (2023). Forty-hertz light stimulation does not entrain native gamma oscillations in Alzheimer's disease model mice. *Nature Neuroscience*, 26(4), 570–578.
- Uchihara, T., Webb, S., & Yanagisawa, A. (2019). The effects of repetition on incidental vocabulary learning: A meta-analysis of correlational studies. *Language Learning*, 69(3), 559–599.
- Wolter, B., et al. (2025). Multi-tier L1–L2 congruency effects in collocation processing.
- Yanagisawa, A., & Webb, S. (2021). To what extent does the involvement load hypothesis predict incidental L2 vocabulary learning? A meta-analysis. *Language Learning*, 71(2), 487–536.
- Yanagisawa, A., Webb, S., & Uchihara, T. (2020). How do different forms of glossing contribute to L2 vocabulary learning from reading? A meta-regression analysis. *Studies in Second Language Acquisition*, 42(2), 411–438.
