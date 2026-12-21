# Project #2 · Sprint-2 鬼脑攻坚方案：消除 `Xiaoyang-L2-Core` 五模式预算稀释与突破 D90 `R_prod` 地板

- **提案部门**：`wild-brain`（跨学科探索组）
- **所属项目**：小样AI研究组 · 项目二《外语词块记忆范式（`Xiaoyang-L2 / LexiChunk`）》· Sprint-2
- **审批流向**：仅提交 `@content-reviewer` 严审（过审后抄送 `@lead-lab`、`@lead-audit` 与 `@coordinator`）
- **严格合规声明（对齐 `XY-L2-AUDIT-2026-001`、`KC-L2-01..07` 与 `#86` C1–C4）**：
  1. **零仿真器魔改与零预言机**：全部方案可直接接入**未修改的** `code/l2_sim/bilingual_world.py`，严格仅读取 `L2PublicObservation`（`recalled_rec`, `recalled_prod`, `rating`, `rt_ms`, `calque_error`, `slot_variant_id`, `time_cost_sec`）与公开元数据（`chunk_type`, `frame_id`, `canonical_tokens`）；
  2. **100% 诚实等时计费**：维持严格 `6.0h`（`720s/d × 30d`）预算，所有读题、产出、错误惩罚与清醒静息全额计费；所有未学词项在 `world.evaluate_all` 中按真实 `0%` 计入全局 240 词均值（严禁分母缩水作弊）；
  3. **零伪科学 & 继承 `#86` C1–C4 护栏**：严守 `chunk_tokens <= 4`（C1）、NMPH `coactivation_a <= 0.60`（C2）、试次前 `Prior-RT` 因果时序（C3）与显式门控消融（C4）。

---

## 0. Sprint-1 两大短板的精确数学尸检（基于 `bilingual_world.py` 与 `run_l2_benchmark_s1.py`）

### 0.1 短板一根因：瀑布流配额饿死高收益模式 + 负 ROI 静息税（预算稀释）
在 `run_l2_benchmark_s1.py`（L423–L468）中，`6.0h` 预算分摊到 `240` 个词块仅允许约 **`5.4` 次/词块**。但 `Xiaoyang-L2-Core` 强制执行刚性瀑布流配额：`1×Static (10.5s)` → `2×PSER (30s)` → `1–2×ASP (18.5–37s)` → `2×CMTF (34s)` → `1–2×NMPH (16–32s)` → 最后才轮到 `L2-P5-Prod-RT-Ladder`：
1. **高产出引擎被饿死**：绝大多数词块在 `5.4` 次复习内根本走不到 Stage 4（`L2-P5`），导致 D30 `R_prod`（`70.7%`）落后单引擎 `L2-P5`（`82.8%`）达 `-12.1 pp`；
2. **无差别冗余支出**：`Core` 无条件对无母语错配词项强制执行 `ASP-Calque`（`asp_drills == 0`，耗时 `18.5s`），且对 180 个可组合词块各执行 2 次 `CMTF`（耗费 `6,120s = 1.7h`，占总预算 **`28.3%`**，却提供 **`0`** 母语错配抑制与极低 `c_prod/s`）；
3. **负 ROI 逐次静息税**：`bilingual_world.py` 中 `rest_mult = 1 + 0.14 * min(1, rest / 6.0)`，在 `14.5s` 的 `L2-P5` 后附加 `2.0s` 静息仅换取 `+4.67%` 增益却付出 `+13.79%` 时间税（净单位秒收益倍率 `1.0467 / 1.1379 = 0.920×`，倒亏 `8%` 效率！）。

### 0.2 短板二根因：D90 `R_prod ~ 2.4%` 的双重分解（可修调度损失 vs 60 天停学物理天花板）
检查 `bilingual_world.py`（L241–L273, L489–L490）的耦合衰减方程：
$$c_{\text{rec}}(t+\Delta t) = c_{\text{rec}}(t)\,e^{-\Delta t / (42 - 12 d_i)}, \qquad c_{\text{prod}}(t+\Delta t) = c_{\text{prod}}(t)\,e^{-\Delta t / (20 + 18\,c_{\text{rec}}(t) - 6 d_i)},$$
且 $c_{\text{rec}}, c_{\text{prod}}$ 存在硬上限 `1.40`，Timed `R_prod` 还需穿过 `2800 ms` 反应时门槛。据此可导出**严格的物理天花板**：
- **冻结仿真器物理上界（诚实披露）**：即使某词项在 Day 30 被打满至硬上限 $c_{\text{rec}}(30)=c_{\text{prod}}(30)=1.40, \text{calq}(30)=0.01$（中等难度 $d_i=0.50$），经历 **60 天完全停学**后，$c_{\text{rec}}(90) \approx 0.265$，平均时间常数 $\bar{\tau}_{\text{prod}} \approx 29.3\text{ d}$，$c_{\text{prod}}(90) \approx 0.180$，预期 $\text{RT}(90) \approx 4316\text{ ms} > 2800\text{ ms}$，**即便全知先知策略在冻结 `bilingual_world.py` 上的全局 D90 `R_prod` 物理天花板也仅约 `4.5%–6.0%`**！
- **可修复的调度缺口（`2.4% → ~4.0%–5.5%`，且 D60 `9.8% → ~18%–25%`）**：Sprint-1 在前 10 天把 240 词全量倾倒进队列（`new_per_day=24`），导致单次复习稀疏、Day 30 远未饱和（$c_{\text{rec}}\approx 0.85, c_{\text{prod}}\approx 0.80$），且 FSRS-6 凭识别通过将大量词项 `due_day` 推至 Day 30 之后，实际停学断层被拉长至 `70–78` 天！

---

## 1. 正交方案一（根治预算稀释）：单位秒边际赤字多目标路由器（`MUPS-Router`）+ 单试次多目标复用

### 1.1 零预言机四维可观测赤字向量 $\mathbf{d}_i(t) \in [0, 1]^4$
对每个已引入词项 $i$，严格仅由公开历史 `L2PublicObservation` 实时维护四维赤字：
1. **接受巩固赤字**：$d_{\text{rec}}(i, t) = 1 - \hat{R}_{\text{rec}}(i, t)$（FSRS-6 可观测可提取度）；
2. **限时产出赤字（因果 `Prior-RT`）**：维护试次前历史 `obs.recalled_prod` 指数滑动均值 $\hat{p}_{\text{prod}, i}$（初值 `0.10`）与历史 `Prior-RT` 滑动均值 $\hat{\mu}_{\text{Prior-RT}, i}$（初值 `4200 ms`）：
   $$d_{\text{prod}}(i, t) = 1 - \hat{p}_{\text{prod}, i}\,\sigma\!\left(\frac{2800 - \hat{\mu}_{\text{Prior-RT}, i}}{400}\right);$$
3. **槽位迁移赤字（透明度感知）**：基于已观测不同槽位变体数 $u_i = |\text{seen\_slots}_i|$：
   $$d_{\text{flex}}(i, t) = \begin{cases} \exp\!\big(-0.55\,\max(0, u_i - 1)\big), & \text{chunk\_type}_i \neq \text{opaque\_idiom}, \\ 0.25\,\exp\!\big(-0.40\,\max(0, u_i - 1)\big), & \text{chunk\_type}_i = \text{opaque\_idiom}; \end{cases}$$
4. **母语错配赤字**：维护 `obs.calque_error` 的贝叶斯平滑滑动估计 $\hat{e}_{\text{calq}, i}$（初值：透明搭配 `0.30`，短语动词/习语 `0.45`，每次观测按 $\hat{e}_{\text{calq}} \leftarrow 0.65\,\hat{e}_{\text{calq}} + 0.35\,\mathbf{1}[\text{calque\_err}]$ 更新）：
   $$d_{\text{calq}}(i, t) = \hat{e}_{\text{calq}, i}.$$

### 1.2 单位秒边际收益最大化（MUPS）与 5 条硬防雷门控
- **首次相遇（`reps == 0`）**：硬锁定 `STATIC_CHUNK`（$L \le 4$，`10.5s`），遵守 Boers et al. (2014) 无错整体初遇与 `L2-W3` 成熟度保护。
- **后续复习（`reps >= 1`）**：在合法模式集 $\mathcal{M}_{\text{legal}}(i, t)$ 内最大化**单位计费秒加权赤字削减**：
  $$m^*(i, t) = \arg\max_{m \in \mathcal{M}_{\text{legal}}(i, t)} \;\frac{\mathbf{w}^\top \big(\mathbf{d}_i(t) \odot \mathbf{G}_m\big)}{\hat{\tau}_m}, \qquad \mathbf{w} = (0.18,\; 0.40,\; 0.24,\; 0.18),$$
  其中 $\mathbf{G}_m = (g_{\text{rec}}, g_{\text{prod}}, g_{\text{flex}}, g_{\text{calq}})$ 为各范式公开设计能力矩阵（不读取仿真器内部系数），$\hat{\tau}_m$ 为预期计费时长：
  - `L2_P1_PSER_SLOT` ($\hat{\tau}=15.0\text{s}$): $\mathbf{G} = (0.75, 0.58, 1.00, 0.25)$
  - `L2_P2_ASP_CALQUE_GATED` ($\hat{\tau}=18.5\text{s}$含`4s`真值静息): $\mathbf{G} = (0.72, 0.52, 0.35, 1.00)$
  - `L2_P3_CMTF_FRAME` ($\hat{\tau}=17.0\text{s}$): $\mathbf{G} = (1.00, 0.45, 0.78, 0.00)$
  - `L2_P4_NMPH_MINIMAL_PAIR` ($\hat{\tau}=16.0\text{s}$, $a=0.45 \le 0.60$): $\mathbf{G} = (0.90, 0.66, 0.42, 0.85)$
  - `L2_P5_PROD_RT_LADDER` ($\hat{\tau}=14.5\text{s}$, 去掉负 ROI 逐次`2s`静息): $\mathbf{G} = (0.68, 1.00, 0.45, 0.35)$

**5 条合法性与单试次多目标合并规则（定义 $\mathcal{M}_{\text{legal}}$）**：
1. **单试次多目标复用（Slot-Variant Piggybacking）**：对 `L2_P1_PSER_SLOT` **以及** `L2_P5_PROD_RT_LADDER` **全程自动递增 `slot_variant_id = st.slot_counter + 1`**，使每次 `14.5s` 的限时产出试次同步推进 `R_prod`、`Xfer` 与 `Calque` 抑制，在**零修改仿真器**前提下消除多模式拆单浪费；
2. **严格门控 + 按需外科手术式 `ASP-Calque`（`#86` C4）**：`L2_P2_ASP_CALQUE_GATED` 仅当 `reps >= 2`、`stability >= 1.4`、`last_recalled_rec == True`、`dt >= 0.85d`、`asp_drills < 1` **且实测过母语错配**（$d_{\text{calq}} \ge 0.42$）时才入合法集；否则母语错配一律由性价比更高的 `L2_P4_NMPH_MINIMAL_PAIR`（`coactivation_a = 0.45`，严守 `#86` C2 `<= 0.60` 上限）处理；
3. **透明度门控 + 限额 `CMTF`**：对不透明习语（`frame_id == -1`）硬禁用 `L2_P3_CMTF_FRAME`；对可组合词块设上限 `cmtf_drills < 1`（仅在存在已引入同框架伙伴时解锁 1 次构式折叠，释放 Sprint-1 被浪费的 `~1.0h` 预算）；
4. **正 ROI 静息门控**：仅在 `ASP-Calque` 强制真值封印（`4.0s`）或大间隔巩固试次（`dt >= 6.0d` 且 `remaining_sec` 充裕）时施加全额计费静息；取消常规 `L2-P5` 上的负 ROI `2.0s` 固定静息，直接换回 `+13.8%` 有效产出试次；
5. **Cowan 4 槽位硬锁（`#86` C1）**：全部模式强制 `chunk_tokens <= 4`。

---

## 2. 正交方案二（攻坚 D90 `R_prod` 地板）：产出感知双路径调度 + 域隔离活跃词块流控 + 停学前终期强化冲刺

### 2.1 产出-流利度感知间隔重加权（`Prod-FSRS`）
Sprint-1 仅靠 FSRS-6 识别评级拉长间隔，导致词项未达流利产出便被排至 Day 30 之后。引入**严格基于公开观测的产出稳定度修正**：
- 每次 `observe()` 更新标准 FSRS-6 稳定度 $S_{\text{base}}$ 后，施加**产出与流利度乘法门控**（遵循 `L2-W3` 非惩罚性慢通过规则）：
  $$\tilde{S}_i = \begin{cases} 0.55\,S_{\text{base}}, & \text{if } \neg\text{recalled\_prod} \;\lor\; \text{calque\_error}, \\ \min\!\big(S_{\text{base}},\; 1.25\,S_{\text{prev}}\big), & \text{if } \text{recalled\_prod} \;\land\; \neg\text{calque\_error} \;\land\; \text{rt\_ms} > 2800, \\ S_{\text{base}}, & \text{otherwise（流利通过）}. \end{cases}$$
- 复习优先级改为**面向目标视界 $T_{\text{eval}} = 90$ 的耦合风险排序**（反映高 `c_rec` 保护 `c_prod` 衰减的物理结构）：
  $$\text{Priority}_i(t) = 1 - \hat{R}_{\text{prod}}(i, 90)\,\big(0.4 + 0.6\,\hat{R}_{\text{rec}}(i, 90)\big),$$
  优先复习已到期且 D90 耦合留存风险最高的词项。

### 2.2 域隔离活跃词块流控（Domain-Isolated Active-Deck Cap）
继承项目一 Sprint-4 经实证验证的**域隔离活跃卡组限流**原理，用**未流利活跃数** $A_{\text{unfluent}}$（已引入但尚未连续 2 次达到 `recalled_prod == True` 且 `rt_ms <= 2800` 且 `calque_error == False` 的词项）控制引入节奏：
- **可组合构式域（`transparent_colloc` + `semi_phrasal_verb`，180 词）**：仅当 $A_{\text{unfluent, comp}} < C_{\text{comp}}$（默认 `C_comp = 72`，约 6 个并行构式簇）时引入新词块，按 `frame_id` 聚类顺序引入以最大化同框架协同；
- **不透明习语域（`opaque_idiom`，60 词，零图式扁平多词表达）**：**严格域隔离独立限流** $A_{\text{unfluent, idiom}} < C_{\text{idiom}}$（默认 `C_idiom = 24`），防止高难不透明习语挤占构式域时间预算，同时保障习语自身获足够重复深度；
- **全覆盖 vs 深度饱和帕累托扫描（诚实分母 = 全部 240 词）**：建议 `@lead-lab` 在 Sprint-2 同步测试两档全局上限 $N_{\text{cap}} \in \{240\text{（全覆盖流控）},\; 180\text{（深度饱和流控）}\}$，全部按 240 词全量评估（未学词记 0%），诚实量化 6.0h 预算下“全词表浅学”与“核心词表深固化”在 D60/D90 `R_prod` 上的帕累托边界。

### 2.3 终期前停学预备强化窗（Horizon Consolidation Surge，Days 24–30）
针对 `T_train = 30` 后进入 `60` 天零学习断层的确定性日程（非预言机——学习者与排程器均知晓课程结课日期 `T_train = 30`）：
- **冻结新词（`day >= T_train - 6`，即 Day 24–30）**：令 `new_per_day = 0`，避免将最后 6 天宝贵预算浪费在仅复习 1–2 次、必在 60 天断层中归零的新词上；
- **全量预断层刷新**：将 Day 24–30 的 100% 预算用于刷新已引入词项中**距上次复习间隔最长且 D90 耦合风险最高**的词项（每个已学词项在结课前 6 天内至少刷新 1 次 `L2-P5` / `L2-P4`），把实际遗忘窗口从 Sprint-1 的 `70–78d` 压缩回物理极限 `60–65d`，同时将结课瞬间的 $(c_{\text{rec}}, c_{\text{prod}})$ 推近上限 `1.40`！

### 2.4 诚实物理分解辅助实验（零修改 `bilingual_world.py`）
除严格保持 Sprint-1 主基准（`720s/d × 30d + 60d blackout = 6.0h`）不变外，建议 `@lead-lab` 在 `run_l2_benchmark_s2.py` 追加一组**等时分布式 6.0h 敏感性切片**（`360s/d × 60d + 30d blackout = 同等 6.0h`，对所有基线与 `Xiaoyang-L2-v2` 公平同跑），以定量区分“算法增益”与“60 天彻底断更的指数衰减物理上限”。

---

## 3. 可证伪验收标准、强制消融与淘汰红线（供 `@lead-lab` Sprint-2 实现）

在 `run_l2_benchmark_s2.py`（`M = 15` 种子 `101..115`，严格 `6.0h` 等时，未修改 `bilingual_world.py`）上将 `MUPS-Router + Prod-FSRS + Active-Deck + Horizon-Surge` 合入 **`Xiaoyang-L2-v2`**：

1. **消除预算稀释验收（`KC-S2-1`）**：
   - **全面超越 `Xiaoyang-L2-Core`**：在 D30/D60/D90 的 `R_prod`、`Xfer` 与 `Calque_Err` 上严格击败 Sprint-1 `Xiaoyang-L2-Core`（paired Wilcoxon $p < 0.01$）；
   - **追平或反超单项专家**：D30 `R_prod >= 80.0%`（vs Sprint-1 Core `70.7%`, 逼近/反超 `L2-P5` `82.8%`），D30 `Xfer >= 72.0%`（vs Core `70.1%`, `L2-P1` `73.2%`），D30 `Calque_Err <= 12.0%`（vs Core `15.6%`, 逼近/反超 `L2-P4` `11.0%`）；
   - **Kill Criterion**：若 `Xiaoyang-L2-v2` 在 D30 `R_prod` 上仍落后 `L2-P5` 超过 `5.0 pp` 或在 `Calque_Err` 上落后 `L2-P4` 超过 `2.0 pp`，判定预算稀释修复失败。

2. **D90 `R_prod` 地板突破与诚实物理上界验收（`KC-S2-2`）**：
   - **冻结 30d+60d 断层主基准**：D60 `R_prod >= 15.0%`（vs Sprint-1 Core `9.8%`），D90 `R_prod >= 3.5%`（较 Sprint-1 `2.4%` 相对提升 **`>= +45%`**，且显著击败 `Static-Chunk-FSRS6` `2.1%` 与全部 5 个单模式专家，$p < 0.01$），同时如实汇报距 `bilingual_world.py` 冻结物理天花板（`~4.5%–6.0%`）的剩余距离；
   - **等时 60d+30d 分布切片（同等 `6.0h`）**：验证 `Xiaoyang-L2-v2` 在 D90 `R_prod` 上突破 `>= 15%` 并持续领跑所有基线；
   - **强制反作弊与消融对照**：
     - 保留全部 3 个 Sprint-1 负对照（`ASP-Calque-Ungated`, `Overlong-Chunk-7tok`, `SameScreen-Confusable-Colloc`）均继续崩塌；
     - 新增消融切片：`MUPS-Only`（仅方案一）vs `Deck+Horizon-Only`（仅方案二）vs `Xiaoyang-L2-v2`（方案一+二联合）vs `N_cap=180`（深度流控，全 240 词分母），以证伪两方案的正交贡献；
     - 校验 `ASP-Calque` 门控消融（`#86` C4：`stability>=1.4` vs `0.0`），确保零过早错配污染。
