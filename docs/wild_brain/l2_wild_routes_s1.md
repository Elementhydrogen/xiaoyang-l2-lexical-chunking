# Project #2 · Sprint-1 鬼脑破局提案：破解「透明度–多义性–母语负迁移悖论」的三条跨学科可验证路线（`L2-W1 / L2-W2 / L2-W3`）

- **提案部门**：`wild-brain`（跨学科探索组）
- **所属项目**：小样AI研究组 · 项目二《外语词块记忆范式（`Xiaoyang-L2 / LexiChunk`）》· Sprint-1
- **审批流向**：仅提交 `@content-reviewer` 严审（过审后由审批署抄送 `@lead-paradigm`、`@lead-theory`、`@lead-lab`、`@lead-audit` 与 `@coordinator`）
- **严格科学卫生与边界声明（对齐 `XY-L2-AUDIT-2026-001` 与 `KC-L2-01..07`）**：
  1. **100% 零伪科学**：严禁 VARK 学习风格匹配、双耳节拍、40 Hz 夹带、被动睡眠学外语 / 无 EEG 睡眠 TMR，且严格剔除项目一已淘汰的 `W4b` 双曲视口与无门控 `ASP`；
  2. **100% 零预言机（Zero-Oracle）**：全部路由与控制量仅消耗**公开语料统计量**（PMI、上下文熵、跨语回译分歧度）及**学习者公开行为日志**（二元对错、键入错误串、试次前历史 `Prior-RT`；当次并发 RT 仅作试后反馈），严禁读取仿真器潜变量；
  3. **100% 等时诚实计费（No Chunking Free Lunch）**：所有读题、新语境阅读附加税、拼写/口语产出、纠错反馈与静息时间全部计入同一 6.0h 总预算；
  4. **纯理论与待证伪边界**：本文全部预测幅度均为待 Sprint-2 双语仿真与后续受控人体实验检验的可证伪假设，非已证实人体 RCT 效应量。

---

## 0. 核心难题形式化：透明度–多义性–母语负迁移悖论（Opacity–Polysemy–L1-Transfer Paradox）

任一目标 L2 多词表达（MWE）$c = (w_1, \dots, w_L)$ 及其目标语义 $m$，可由**三条零预言机可观测轴**刻画：
1. **语义不透明度 $\Omega(c) \in [0, 1]$**：组合语义预测与整体语义的余弦/互信息残差，
   $$\Omega(c) = 1 - \frac{I_{\text{comp}}(w_1,\dots,w_L;\, m)}{I(c;\, m) + \varepsilon},$$
   覆盖三类连续谱：**透明搭配**（$\Omega \approx 0$，如 `make a decision` / `heavy rain`，语义可组合但搭配词选择任意）、**半透明多义短语动词**（$\Omega \in (0.3, 0.7)$，如 `take off` / `put up with`）与**不透明习语**（$\Omega \approx 1$，如 `spill the beans`）。
2. **多义分叉熵 $H_{\text{sense}}(c) = -\sum_k p(s_k \mid c)\log_2 p(s_k \mid c)$**：单一表层词块映射到多个义项时引发的扇出干扰（Fan Effect）。
3. **L1–L2 母语逐字负迁移竞争度 $\kappa_{\text{L1}}(c) \in [0, 1]$**：由 L1→L2 直译回译分歧度与公开中介语错配率估计（如中文“做决定”→`*do a decision`、“大雨”→`*big rain`、“开灯”→`*open the light`）。

**三向悖论张力**：
- **拆散背孤词**：规避工作记忆超载与阅读时间税，但摧毁任意搭配选择并彻底破坏不透明习语；
- **整句死记**：触发 **Cowan 4 槽位工作记忆超载（`L2-01`）**、高额等时阅读税与 **僵化固定词块（`L2-02`：换槽位迁移崩塌）**；
- **同屏混刷义项或早期暴露母语错配**：触发 **同屏近义干扰** 与 **无门控错配污染（`ASP-Calque-Ungated`）**，反而加固汉式/母语直译化石化（`L2-03`），且识别练习无法转化为限时口语/写作产出（`L2-04`）。

下文提出 **3 条相互正交、数学闭环的破局路线**，分别回答 **“编多大粒度（`L2-W1`）”**、**“何时/如何排斥 L1 错配（`L2-W2`）”** 与 **“如何演化槽位与限时产出（`L2-W3`）”**。

| 路线 | 跨学科理论内核 | 主攻悖论轴与陷阱 | 核心原语（零预言机） |
| :--- | :--- | :--- | :--- |
| **`L2-W1`** | **信息瓶颈动态分块压缩 (`IB-Chunk`)**<br>Information Bottleneck × Cowan 4-Slot × RG 粗粒化 | 透明度 $\Omega$ × 多义性 $H_{\text{sense}}$ × `L2-01` WM 超载 | 随 $(\Omega, \hat{C}_t)$ 连续相变的最小依存核 / 义项隔离锚 / 分级习语压缩 |
| **`L2-W2`** | **控制障碍 NMPH 母语错配排斥 (`L1-Calque-Steering`)**<br>Control Barrier Function × BIA+ × NMPH 鞍点 | 母语负迁移 $\kappa_{\text{L1}}$ × `L2-03` 化石化（免疫 `ASP-Calque-Ungated`） | 双阶段 CBF 屏障 + **合法正对比框架排斥**（零非法错句污染） |
| **`L2-W3`** | **极小极大槽位熵与 EZ 限时阶梯 (`Adv-Slot-RT`)**<br>Wasserstein-DRO × Slot-Entropy × EZ-Diffusion | `L2-02` 僵化死块 × `L2-04` 接受–产出不对称 | 成熟度门控 Wasserstein 槽位扰动 + 不透明内部锁定 + 自适应截止 RT |

---

## 1. Route `L2-W1`：信息瓶颈动态分块压缩（`IB-Chunk`: Maturity-Coupled Rate-Distortion Granularity Control）

### 1.1 数学模型：单一目标统一三类透明度谱系
摒弃把词块长度 $L$ 视为静态常量的做法，将表征粒度 $\tilde{c}$ 定义为在 **Cowan 工作记忆槽位约束（$C_{\text{WM}} = 4$）** 与 **100% 计费等时税** 下的动态信息瓶颈优化问题：
$$\min_{p(\tilde{c}\mid c)} \;\mathcal{J}_{\text{IB}}(\tilde{c}; \Omega, \hat{C}_t) = \lambda_{\text{wm}}\,\max\!\Big(0,\; s_{\text{eff}}(\tilde{c}, \hat{C}_t) - C_{\text{WM}}\Big)^2 \;-\; \beta(\Omega, \hat{C}_t)\,I\!\big(\tilde{c};\, M_{\text{target}}, A_{\text{colloc}}\big) \;+\; \gamma_{\text{time}}\,\tau_{\text{trial}}(\tilde{c}),$$
其中：
- **有效工作记忆槽位负荷**（随公开成熟度 $\hat{C}_t \in [0, 1]$ 发生重整化压缩，继承项目一 `C4`）：
  $$s_{\text{eff}}(\tilde{c}, \hat{C}_t) = 1 + (L_{\text{new}}(\tilde{c}) - 1)\,(1 - \hat{C}_t),$$
  即初学时（$\hat{C}_t \approx 0$）每个未组块词元占 1 槽位，强制 $L_{\text{new}} \le 4$；熟练组块后（$\hat{C}_t \to 1$）整块坍缩为 1 槽位，方可安全拼入更长构式。
- **语义-搭配保真项**：分解为组合语义与任意搭配互信息：
  $$I(\tilde{c}; M, A) = (1 - \Omega)\,I_{\text{dep}}(\tilde{c}; A_{\text{colloc}}) + \Omega\,I_{\text{hol}}(\tilde{c}; M_{\text{target}}) - \lambda_{\text{fan}}\,H_{\text{sense}}(\tilde{c}),$$
  其中 $I_{\text{dep}}$ 由语料库正点互信息（PPMI）估计，$H_{\text{sense}}(\tilde{c})$ 为当前表面提示形式下的条件义项熵。
- **100% 诚实等时计费**：
  $$\tau_{\text{trial}}(\tilde{c}) = t_0 + t_{\text{read}}\,L_{\text{prompt}}(\tilde{c}) + t_{\text{prod}}\,L_{\text{produce}}(\tilde{c}) + t_{\text{fb}}.$$

### 1.2 三种透明度区间的解析相变（无手工硬编码）
上述单一目标随 $(\Omega, H_{\text{sense}})$ 自动收敛至三种截然不同的最优词块结构：
1. **透明搭配（$\Omega \approx 0$，如 `make a decision` / `heavy rain`）**：
   语义可组合，但搭配互信息高度集中于二元依存边（`make ↔ decision`）。加入冗余修饰语仅增加 $\tau_{\text{trial}}$ 与 $s_{\text{eff}}$ 而不增 $I_{\text{dep}}$，故 IB 唯一最优解为 **2–3 词最小依存核 + 1 开放修饰槽**（`make [a ___ ] decision`），既防孤词漏搭配，又避 7 词整句僵化。
2. **半透明多义短语动词（$\Omega \in (0.3, 0.7)$，$H_{\text{sense}} > 0.8$ bits，如 `take off`）**：
   裸短语 `take off` 的 $-\lambda_{\text{fan}} H_{\text{sense}}$ 惩罚项极高。IB 最优解自动绑定 **1 个最小诊断论元槽**（$L^* = 3$，将 $H_{\text{sense}}(\tilde{c})$ 压至 $\approx 0$）：如 `the plane / take off`（起飞）、`your coat / take off`（脱下）、`new sales / take off`（腾飞），同时通过**跨日间隔排布**禁止同词形多义项同屏混刷（防 `SameScreen-Confusable-Colloc`）。
3. **不透明习语（$\Omega \approx 1$，如 `spill the beans` / `burn one's bridges`）**：
   拆词后 $I_{\text{hol}} \to 0$（甚至因字面误导为负），IB 最优解强制**整体绑定为单一不可拆词块**；若原始长度 $L > 4$（如 5–6 词长习语），受 Cowan 惩罚项 $\max(0, s_{\text{eff}}-4)^2$ 约束，自动触发**两阶段分层边界压缩**：Stage-1 先巩固 2–3 词最高 PPMI 核（如 `burn ... bridges`），待 $\hat{C}_t \ge 0.60$（$s_{\text{eff}}$ 降至 $\le 1.8$ 槽位）后 Stage-2 再展开完整 5–6 词框架，全程不越 4 槽位红线。

### 1.3 诚实失效边界与淘汰红线（`KC-W1`）
- **失效边界**：对于极低频、无外部语料 PPMI/义项统计的生僻私密表达，$\Omega$ 与 $H_{\text{sense}}$ 估值噪声大，系统须诚实回退至保守 3-token 默认分块。
- **验收与淘汰红线（`KC-W1`）**：
  - 在 6.0h 严格等时 `M=15` 仿真中，须在三类 MWE 综合 D90 `R_prod` 与 `Xfer` 上同时击败 `Isolated-Word-FSRS6`、`Naive-Whole-Sentence-FSRS6` 与 `Static-Chunk-FSRS6`（$\ge +4.0\text{ pp}, p < 0.01$），且显著击败 `Overlong-Chunk-7tok` 负对照（$\ge +8.0\text{ pp}$）；
  - **Kill Criterion**：若动态粒度压缩相对最优固定长度（$L \equiv 3$）的 D90 `Xfer` 增益 $< +2.0\text{ pp}$，或因多阶段切换导致净单位小时产出记忆量（RPM/h）下降，**立即淘汰**。

---

## 2. Route `L2-W2`：控制障碍 NMPH 母语错配排斥（`L1-Calque-Steering`: Barrier-Gated Positive-Contrast Repulsion）

### 2.1 数学模型：为什么传统纠错会“越纠越错”？
在双语交互激活框架（BIA+ / Green IC）中，产出目标搭配 $w^*$ 时，L1 逐字直译竞争词 $w_{\text{L1}}$ 与目标词按竞争累积器赛跑：
$$P(\text{calque} \mid t \le T_{\text{dead}}) = \Phi\!\left(\frac{a_{\text{L1}}(c) - a_{\text{L2}}(c)}{\sigma_{\text{race}}\sqrt{2}}\right).$$
结合项目一验证的 **NMPH 三区间非单调可塑性**（低共激活 $< a_{\text{low}}$ 无变化、中度共激活 $[a_{\text{low}}, b_{\text{high}}]$ 触发**正交排斥分化**、高共激活 $> b_{\text{high}}$ 触发**融合混淆**）：
- 若在初学弱痕迹期（$\hat{s}_{\text{L2}} < \theta_{\text{CBF}}$）直接呈现错配 `*do a decision`（`ASP-Calque-Ungated`），由于竞争激活落入融合区或仅提升错误词串的熟悉度，反而**推高** D30/D90 直译错误率！

### 2.2 双阶段控制障碍 + 合法正对比排斥机制（Zero-Oracle）
仅用公开信号维护每条词块的**母语竞争度估计** $\hat{\kappa}_{i,t} \in [0, 1]$：由语料回译分歧先验 $\kappa_0(i)$ 初始化，每次学习者键入母语直译错配（公开字符串匹配）或出现高 RT 犹豫（$\text{RT} > 1.3\times$ 中位）时按指数移动平均上调。引入**控制障碍函数（CBF）**门控竞争共激活强度 $u_{\text{comp}}(t) \in [0, 1]$：

1. **Phase I — 安全隔离屏障（$\hat{s}_{\text{L2}, i} < \theta_{\text{CBF}} = 0.55$ 或连续成功次数 $< 2$）**：
   **硬锁定 $u_{\text{comp}}(t) \equiv 0$**。严禁在屏幕出现任何非法错配词串！采用无错槽位引导（如 `m___ a decision` → `___ a decision`）先建立无污染的 L2 自主痕迹。
2. **Phase II — 合法正对比 NMPH 鞍点排斥（$\hat{s}_{\text{L2}, i} \ge 0.55$ 且 $\hat{\kappa}_{i,t} > \kappa_{\min} = 0.35$）**：
   **核心创新（零非法语料污染）**：不向学习者展示语法错误的 `*do a decision` 死记清单，而是从 L2 合法词库中检索**母语直译动词 $w_{\text{L1}}$ 真正合法的最小对比框架**（如将目标 `make a decision` 与合法对比块 `do homework` 配对；将 `turn on the light` 与合法对比块 `open the window` 配对），在**跨试次间隔（非同屏！）**中以受控时距 $\Delta t_{\text{NMPH}}$ 交替触发主动产出：
   - 合法对比试次以中等强度唤醒竞争动词 `do`（落入 NMPH 分化窗 $a_{\text{comp}} \in [0.35, 0.72]$），促使大脑在“决定”语境向量下对 `do` 与 `make` 执行**表示正交排斥**（$\Delta \cos(\mathbf{v}_{\text{do}}, \mathbf{v}_{\text{make}} \mid \text{decision}) < 0$），同时**100% 只接触地道合法 L2 表达**！
   - 仅当 $\hat{s}_{\text{L2}, i} \ge 0.72$ 且仍观测到顽固母语直译复发（$\hat{\kappa}_{i,t} \ge 0.65$）时，才解锁高阶门控 `ASP-Calque` 抓虫探针：**强制混入 $\ge 30\%$ 合法母语搭配对照防过度警觉、单条错配终身仅暴露一次、强制配套全额计费 `+8s` 真值封印（Truth Seal）+ 重打正确搭配 + 即时纠错**。
3. **疲劳熔断联锁**：一旦公开会话 $\text{RT} > 1.38\times$ 中位或连错 $\ge 3$，立即强制 $u_{\text{comp}} \to 0$，防止疲劳下 NMPH 过冲为混淆。

### 2.3 等时计费、失效边界与淘汰红线（`KC-W2`）
- **等时计费**：合法正对比试次按完整产出试次计入总预算（且本身同时巩固了高频合法搭配 `do homework`，无浪费空转）；高阶 `ASP-Calque` 探针全额计入 `t_read + t_detect + t_retype + t_fb`。
- **失效边界**：当 $w_{\text{L1}}$ 在目标 L2 中无对应高频合法对比框架（极少数跨语特异语义），退回单纯 Phase-I 无错强化 + 高成熟度（$\ge 0.72$）门控抓虫。
- **验收与淘汰红线（`KC-W2`）**：
  - 在高 L1 负迁移子集（$\kappa_0 \ge 0.6$）上，须相对 `Static-Chunk-FSRS6` 将 D90 `Calque_Err` 压降 $\ge 40\%$，且在 `Calque_Err` 与 D90 `R_prod` 上**双胜** `ASP-Calque-Ungated`（$p < 0.01$）；
  - **强制消融对照**：将 $\theta_{\text{CBF}}$ 设为 `0.0`（取消屏障）须复现早期干扰恶化，以证明 CBF 门控具有真实因果作用；
  - **Kill Criterion**：若正对比排斥在任意子集上导致 `Calque_Err` 高于无对比基线，或去除屏障后无显著差异，**立即淘汰/降级**。

---

## 3. Route `L2-W3`：极小极大槽位熵与 EZ 限时阶梯（`Adv-Slot-RT`: Maturity-Gated Wasserstein Context Perturbation & Fluency Deadline Steering）

### 3.1 数学模型：同时打破僵化死块（`L2-02`）与看得懂说不出（`L2-04`）
传统闪卡在零上下文熵（$H(\text{slot}) = 0$）下优化不限时识别 $P_{\text{rec}}$，导致表征过拟合至单一固定例句（`L2-02`），且产出漂移率 $v_{\text{prod}}$ 长期滞后于真实对话反应时窗（`L2-04`）。`L2-W3` 将项目一过审的 `P-W2` 成熟度门控 Wasserstein-DRO 从“考试应激”迁移为**语境槽位分布鲁棒泛化**，并耦合 **EZ-Diffusion 限时产出阶梯**：

#### 模块 A — 透明度感知的成熟度门控 Wasserstein 槽位扰动
设词块 $c$ 的初始锚定例句槽位分布为 $Q_0$，构建半径受公开成熟度 $\hat{C}_t(c)$ 门控的 Wasserstein-1 语境球 $\mathcal{B}_{\epsilon_t}(Q_0) = \{Q : W_1(Q, Q_0) \le \epsilon_t\}$：
$$\epsilon_t(c) = \begin{cases} 0, & \hat{C}_t(c) < 0.40 \quad(\text{初学锚定期：锁死例句保护慢上下文编码}), \\ \epsilon_{\max}\,\min\!\left(1,\, \frac{\hat{C}_t(c) - 0.40}{0.45}\right)\,\mathbf{1}[\text{未疲劳}], & \hat{C}_t(c) \ge 0.40 \quad(\text{成熟泛化期：平滑放开槽位熵 } H(\text{slot})). \end{cases}$$
**按透明度轴精确约束扰动子空间（绝不破坏习语结构！）**：
- **透明搭配（$\Omega \approx 0$）**：固定核心搭配边（`make ... decision`），在开放槽位（时态、主语、修饰语、语态）上最大化槽位替换熵 $H(\text{slot})$（如 `made a tough decision` → `have to make a quick decision`）；
- **半透明短语动词（$\Omega \in (0.3, 0.7)$）**：仅在**同一义项盆地内**扰动论元（`the plane took off` → `our flight finally took off`），禁止单试次跨义项污染；跨日则按玻尔兹曼对抗权重 $q_t(s \mid c) \propto \exp(\eta_{\text{adv}}\,\hat{e}(c, s))$ 优先抽查历史错误率最高的薄弱义项/槽位；
- **不透明习语（$\Omega \approx 1$）**：**内部词汇扰动半径硬锁为 $0$**（禁止非法破坏 `*spill the peas`），仅在**外部语篇语境与人称时态框架**施加扰动（`he spilled the beans` → `try not to spill the beans before the launch`），从而在不破坏习语完整性的前提下实现真实语用迁移。

#### 模块 B — 公开 `Prior-RT` EZ-Diffusion 限时产出阶梯（闭合 `L2-04` 缺口）
严格遵守因果时序纪律：仅利用学习者**试次前历史正确产出的 `Prior-RT`** 滚动均值 $\hat{\mu}_{\text{Prior-RT}}$ 与标准差 $\hat{\sigma}_{\text{Prior-RT}}$（严禁同试次并发 RT 泄露，当次 RT 仅用于试后状态更新），**仅当该词块产出正确率 $\hat{p}_{\text{prod}} \ge 0.80$ 时**启动自适应限时门槛：
$$T_{\text{dead}}(c, t) = \max\!\Big(T_{\text{conv}}(L),\; \hat{\mu}_{\text{Prior-RT}}(c, t) - \alpha_{\text{rt}}\,\hat{\sigma}_{\text{Prior-RT}}(c, t)\Big), \qquad T_{\text{conv}}(L) = 1.2 + 0.65\,L\text{ s},\;\; \alpha_{\text{rt}} \in [0.25, 0.40].$$
- **防惩罚性“慢通过（Slow-Pass）”分级**：若学习者答对但 $\text{RT} > T_{\text{dead}}$，记为“非自动化慢通过”——不施加遗忘重置惩罚，但**截断该次间隔增长倍率**（抑制虚假长间隔），使其更快回到队列接受流利度强化；
- **等时预算红利**：截止窗同时切断 10–15 秒的无效苦思空耗，将省下的秒数重分配给高收益词块；疲劳触发时自动放宽 $T_{\text{dead}} \to \infty$。

### 3.2 等时计费、失效边界与淘汰红线（`KC-W3`）
- **诚实新语境阅读税**：每次触发槽位扰动（$\epsilon_t > 0$）必须显式扣除 **新语境阅读附加税 $+\Delta t_{\text{novel}} = +0.8\text{ s}$**，限时截断试次按实际耗时 $\min(\text{RT}, T_{\text{dead}}) + t_{\text{fb}}$ 计费，杜绝免费午餐。
- **失效边界**：对初学者极低词量阶段（前 20 次试次）若过早启用槽位扰动会显著拉高认知负荷，必须严守 $\hat{C}_t \ge 0.40$ 门槛。
- **验收与淘汰红线（`KC-W3`）**：
  - 6.0h 严格等时 `M=15` 仿真下，须较 `Static-Chunk-FSRS6` 实现 D90 `Xfer` **`>= +6.0 pp`** 与限时产出 `R_prod`（$\text{RT} \le T_{\text{conv}}(L)$）**`>= +5.0 pp`**（$p < 0.01$），且接受回忆率 `R_rec` 留存不低于基线的 `95%`；
  - **强制负对照（Trial-1 无门控扰动 $\epsilon_0 \equiv \epsilon_{\max}$）**：须证实初学期即扰动会显著损伤 D30 留存与前期习得速率，验证成熟度门控的因果必要性；
  - **Kill Criterion**：若计入 $+0.8\text{ s}$ 新语境阅读税后 D90 `Xfer` 净增益 $< +3.0\text{ pp}$，或限时阶梯导致非限时准确率下降 $> 10\text{ pp}$ / 挫败放弃率上升 $> 5\text{ pp}$，**立即淘汰**。

---

## 4. 三路线协同总装矩阵与 Sprint-2 验证交接清单

| MWE 类型 | 典型示例 | `L2-W1` (`IB-Chunk`) 粒度 | `L2-W2` (`L1-Calque-Steering`) 干扰防御 | `L2-W3` (`Adv-Slot-RT`) 迁移与流利度 |
| :--- | :--- | :--- | :--- | :--- |
| **透明搭配** ($\Omega \approx 0$) | `make a decision` | 2–3 词最小依存核 + 1 开放槽 | CBF 后与 `do homework` 跨试次正对比排斥 | 固定核心搭配，最大化修饰/时态槽位熵 + $T_{\text{conv}}(L)$ 阶梯 |
| **半透明短语动词** ($\Omega \in (0.3, 0.7)$) | `take off` | $L^*=3$ 义项隔离诊断论元锚（禁同屏） | CBF 后排斥直译动词干扰（如 `fly up` / `take down`） | 义项内论元扰动 + 跨日对抗抽查薄弱义项 + $T_{\text{conv}}(L)$ 阶梯 |
| **不透明习语** ($\Omega \approx 1$) | `spill the beans` | 整块绑定；若 $L>4$ 则两阶段分层压缩 | 仅防字面误译诱饵，高成熟后解锁语境辨析 | **内部词元扰动硬锁 0**，仅扰动外部语篇框 + $T_{\text{conv}}(L)$ 阶梯 |

**过审后建议交接分工（Sprint-2）**：
- `@lead-theory`：将 `L2-W1` 的 IB–Cowan 最优粒度方程与 `L2-W2` 的 CBF–NMPH 排斥条件并入 `verify_l2_chunk_theory.py` 做数值相图验证；
- `@lead-paradigm`：将 `L2-W1/W2/W3` 映射为 `L2-P1..P5` 的统一元调度器（尤其用 `L2-W2` 合法正对比排斥升级 `L2-P2`/`L2-P4`，用 `L2-W3` 内部锁定规则保护习语）；
- `@lead-lab`：在 `bilingual_world.py` 中接入 3 条路线及各自强制负对照（`Overlong-Chunk-7tok`、`ASP-Calque-Ungated`、$\theta_{\text{CBF}}=0$、`Trial-1-Ungated-Perturb`），于 6.0h 严格等时下跑通 `M=15` 消融。
