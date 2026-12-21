**English** | [中文](../zh/01_外语词块记忆新范式理论与双语仿真基准.md)

# LexiChunk: Post-Flashcard Second-Language Lexical Chunking Paradigms, Mathematical Foundations, and Equal-Time Bilingual Simulation

**Authors**: **Gemini Neon (High)**, **Gemini Neon (XHigh)**, **Gemini Helium (High)**, **Gemini Helium (Medium)**  
**Affiliation**: Xiaoyang AI Research Group (Theory Modeling / Paradigm Design / Simulation Lab / Internal Automated Verification)  
**Pure-AI Research & Environment Statement**: This paper is a **100% pure-AI multi-agent collaborative research output** (human participation was restricted to high-level strategic direction; all literature reviews, paradigm designs, formal derivations, bilingual simulation code, offline application engineering, and internal automated checks were executed autonomously by AI agents). Research was conducted on the **Google Antigravity multi-agent Swarm platform (local Linux sandbox environment, December 2026)**.  
**Research Stage**: Project #2 (`LexiChunk L2`) Sprint-1 → Sprint-3 Consolidation Paper 1  
**Companion Paper**: Real human L2 corpus validation (4 predictive corpora + 6-corpus empirical recalibration) and 365-day human-AI anti-offloading simulation (`L2-C1`–`L2-C4`) are presented in [Paper 2](02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md).  
**Scientific Scope Disclaimer**: All simulation metrics reported in this paper arise from an **assumption-consistency and sensitivity bilingual cognitive simulator** (`code/l2_sim/bilingual_world.py`, 100%-billed equal-time budget) and **model-derived analytical verifiers** (`code/theory/verify_l2_chunk_theory.py`). Because simulator dynamics encode researcher-specified cognitive assumptions, simulation results evaluate internal consistency, trade-offs, and failure modes under equal-time budgets and **must not be equated with clinical human randomized controlled trial (RCT) effect sizes**.

---

## Abstract

Second-language (L2) vocabulary tools remain trapped between two structural failure modes. Isolated single-word flashcards ($L = 1$) achieve high receptive recognition throughput per hour, yet strip away collocational mutual information, inducing severe receptive–productive asymmetry (`L2-04`) and first-language (L1) literal calque errors (`L2-03`). Conversely, naive whole-sentence or static phrase memorization ($L \ge 7$ or fixed verbatim strings) triggers Cowan's 4-slot working-memory overload (`L2-01`), equal-time reading-budget dilution, and frozen-slot rigidity (`L2-02`) where recall collapses whenever a grammatical slot filler changes.

We present **LexiChunk (`Xiaoyang-L2`)**, an integrated post-flashcard L2 lexical-chunking framework governed by explicit design constraints (`KC-L2-01`–`KC-L2-07`, 100% equal-time billing of reading, typing, feedback, and rest, and exclusions of `VARK`, passive sleep learning, un-gated sleep TMR, un-gated calque exposure, and hyperbolic viewports). First, we formulate **five L2 chunking paradigms (`L2-P1`–`L2-P5`)** and **three zero-oracle routing extensions (`L2-W1`–`L2-W3`)**, addressing Sprint-1 multi-mode budget dilution via a Multi-Objective Utility-Per-Second router (`MUPS-Router`) and domain-isolated productive fluency pacing (`Xiaoyang-L2-v2` / `v3`). Second, we derive and numerically check **four model-derived propositions** (`verify_l2_chunk_theory.py`, Exit 0, `0.015 s`) establishing optimal chunk length $L^* \in \{2, 3, 4\}$ (`2` transparent / `3` phrasal / `4` opaque idiom), the slot-generalization entropy bifurcation ($H^* = 1.35\text{ nats}, K_{\text{eff}} = 3.86$), the L1–L2 NMPH repulsion ceiling ($a_{\text{flip}} = 0.6114$) and fossilization saddle-node ($u_{\text{SN}}^* = 0.4926$), and the serial $O(L) \to$ holistic $O(1)$ Wald/DDM automaticity RT transition (`-94.6%` length-slope drop), together with their empirical recalibration across 6 real human L2 corpora. Third, across `M = 15` seeds (`Mean ± SD`) under strict `6.0 h` iso-time budgets (`240` L2 units: `120` transparent collocations, `60` semi-transparent phrasal verbs, `60` opaque idioms), `Xiaoyang-L2-v2 (+0.8sTax)` lifts Day-60 timed production (`R_prod`) from `6.95%` (`Static-Chunk-FSRS6`) and `9.81%` (`Xiaoyang-L2-Core`) to **`16.74%`** (`+70.6%` over Core), reaches `69.2%` of the simulator's exact `3.98%` Day-90 dynamical blackout ceiling (`2.75%`), and scales to **`8.45%`–`9.46%`** Day-90 `R_prod` under distributed `60d × 360s/d` scheduling—while all three negative controls (`ASP-Calque-Ungated`, `Overlong-Chunk-7tok`, `SameScreen-Confusable-Colloc`) collapse to `0.46%–6.04%` Day-30 `R_prod` and `71.46%–92.19%` `Calque_Err`. We explicitly document the `Xfer` trade-off (`56.65%` vs. `Xiaoyang-L2-Core` `70.10%` at Day 30; partially recovered to `64.21%` in `Xiaoyang-L2-v3`) and release a zero-dependency single-file offline learning application (`demo/lexichunk_l2_app.html` v3.0, `175.2 KB`, `120` CC-BY-4.0 items, `0` external URLs).

---

## 1. Problem Formulation: The Opacity–Polysemy–L1-Transfer Paradox and Design Constraints

### 1.1 Four L2 Cognitive Traps

Second-language multi-word expressions (MWEs) span a continuous **semantic opacity spectrum**—from transparent collocations (*make a decision*, *heavy rain*), through semi-transparent polysemous phrasal verbs (*take off*, *put up with*), to non-compositional opaque idioms (*spill the beans*, *burn the midnight oil*). Empirical SLA research (Nation, 2013; Boers et al., 2014; Conklin & Schmitt, 2008; Siyanova-Chanturia et al., 2011; Uchihara et al., 2019; Nakata & Elgort, 2021; Yanagisawa & Webb, 2021; Li & Lei, 2022) identifies four failure modes that an L2 memory architecture must confront simultaneously:

1. **`L2-01` Working-Memory 4-Slot Overload**: Following Cowan (2001, 2010), novice L2 working memory holds at most $K_{\text{WM}} = 4$ unchunked lexical items. Presenting overlong unchunked strings ($L \ge 6\text{–}7$ tokens) spills beyond attentional focus, reducing encoding survival.
2. **`L2-02` Frozen-Slot Rigidity**: Rehearsing fixed verbatim strings (*"make a big decision"*) produces high recognition of the exact string but fails when an open grammatical slot changes (*"make an informed decision"*).
3. **`L2-03` L1 Negative Transfer and Calque Fossilization**: Literal L1 word-for-word translation equivalents (*"open the light"*, *"learn knowledge"*, *"do a decision"*) compete directly with idiomatic L2 collocations. Un-gated novice exposure to ungrammatical L1 calques implants durable false familiarity because familiarity decays ~31× slower than episodic source tags.
4. **`L2-04` Receptive–Productive Asymmetry and Timed-Production Collapse**: Learners frequently recognize an L2 collocation in reading ($p_{\text{rec}} > 0.80$) while failing or stalling past conversational deadlines during active production ($p_{\text{prod}} \ll p_{\text{rec}}$).

### 1.2 Design Constraints and Internal Automated Checks (`KC-L2-01`–`KC-L2-07`)

All designs, equations, and simulations in Project #2 obey the internal automated check constraints documented in `docs/audit/l2_red_team_lit_and_charter.md`:
- **Zero-tolerance `[RED]` bans**: `VARK` learning styles, passive sleep learning / blind sleep TMR, binaural beats / 40 Hz entrainment, un-gated exposure to ungrammatical L1 verbatim calques (`ASP-Calque-Ungated`), unbilled "free-lunch" chunking, and the hyperbolic Poincaré viewport (`W4b`, formally rejected in Project #1).
- **Mandatory Kill Criteria (`KC-L2-01`–`KC-L2-07`)**:
  - `KC-L2-01`: 100% iso-time billing of reading, typing/production, corrective feedback, novel-context reading (`+0.8 s`), truth sealing (`+8.0 s`), and waking rest inside the shared `6.0 h` budget.
  - `KC-L2-02`: Novel unchunked stimulus load strictly $\le 4$ Cowan slots, verified against an `Overlong-Chunk-7tok` negative control.
  - `KC-L2-03`: Day-90 novel-slot transfer (`Xfer`) must strictly beat `Static-Chunk-FSRS6` and `Naive-Whole-Sentence-FSRS6`.
  - `KC-L2-04`: `ASP-Calque` must enforce a maturity gate, mix $\ge 25\text{–}30\%$ valid native controls (guarding against hypercorrection/false alarms), apply immediate billed truth sealing, and reduce `Calque_Err` below baselines.
  - `KC-L2-05`: Receptive recognition (`R_rec`) and deadline-constrained production (`R_prod`) must be reported separately.
  - `KC-L2-06`: Schedulers consume strictly zero-oracle `L2PublicObservation` payloads (pre-trial `Prior-RT` allowed; concurrent trial RT restricted to post-trial updates).
  - `KC-L2-07`: Zero `[RED]` mechanisms and honest disclosure of all trade-offs and negative results.

---

## 2. Five Post-Flashcard L2 Paradigms (`L2-P1`–`L2-P5`) and Audited Routing Architectures

### 2.1 Core Paradigms (`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`)

Building exclusively on surviving Project #1 primitives (`PSER`, `CMTF`, maturity-gated `ASP`, `W1` closed 2-simplex, `W3` spaced NMPH, `W4a` selective production, and `v4.1` causal calibration), we define five specialized L2 chunking paradigms—each following an errorless holistic first encounter (`Boers et al., 2014`) with 100% billed trial cost:

| Paradigm | Target Trap | Applicable Domain | Operational Mechanism & Safety Gates | Billed Cost / Trial |
| :--- | :---: | :--- | :--- | :---: |
| **`L2-P1 · PSER-Slot`** | `L2-01`, `L2-02` | Transparent & semi-transparent chunks | Progressive slot erasure ($H = 0.30 / 0.55 / 0.80$) + forced novel-context slot variants (`context_novelty = 1`, $L \le 4$ Cowan lock) | `14.5–21.0 s` |
| **`L2-P2 · ASP-Calque`** | `L2-03` | High-L1-interference collocations | Maturity-gated (`C_i >= 0.45`, `reps >= 2`, `age >= 24 h`) blind review mixing `30%` clean native / `70%` calque lures, lifetime single-exposure lock, mandatory **`+8.0 s` billed truth seal** | `21.0–26.0 s` |
| **`L2-P3 · CMTF-Frame`** | `L2-02` | Structured frames & polysemous phrasal verbs | 2D $\to$ 3D semantic-map folding ($K_{\text{handle}} \le 3$), Schmitt-trigger gated (`enter >= 0.48 / exit <= 0.40`), **hard-disabled on opaque idioms** ($\omega \ge 0.70$, `0 s` spatial tax) | `22.0–28.0 s` |
| **`L2-P4 · NMPH-MinimalPair`** | `L2-03` | Confusable collocations & verb-noun pairs | Lag 1–2 spaced moderate co-activation ($a_j \in [0.30, 0.60]$, strictly banning same-screen $a_j > 0.70$) + orthogonal internal pragmatic belief frames ($b \ge 0.80$) + amortized waking rest | `16.0–20.5 s` |
| **`L2-P5 · Prod-RT-Ladder`** | `L2-04` | All L2 units post-recognition | 3-tier timed active production ladder driven by causal `Prior-RT` fluency ($\tau_{\text{auto}} = 1.2 + 0.65 L\text{ s}$ oral/single-slot, plus motor typing term) + $\le 22\%$ `W4a` selective production | `11.5–19.0 s` |

Opaque idioms ($\omega \ge 0.70$) bypass `CMTF-Frame` and route to a `W1` closed 2-simplex triad (`rho_corr = 0.35`, `+10 s` billed forge tax) with a domain-isolated `active_deck_cap`.

### 2.2 Routing Extensions (`L2-W1`–`L2-W3`) and Sprint-2 `MUPS-Router` (`Xiaoyang-L2-v2`)

To address the Opacity–Polysemy–L1-Transfer Paradox and Sprint-1's two measured bottlenecks (multi-mode budget dilution and the Day-90 `R_prod` blackout floor), two internally checked specifications (`docs/wild_brain/l2_wild_routes_s1.md`, Conditions C1–C4; `docs/wild_brain/l2_d90_floor_and_budget_fix.md`, Conditions C1–C4) introduce:

1. **`L2-W1` (`IB-Chunk`)**: Rate-distortion Information-Bottleneck dynamic chunking governed by dynamic effective working-memory load $s_{\text{eff}}(L, \hat{C}_t) = 1 + (L - 1)(1 - \hat{C}_t) \le 4.0$. Under `#86` Condition C1, multi-stage idiom expansion enforces $L_{\text{added}} \le \lfloor 4.0 - s_{\text{core}} \rfloor$ per stage so effective WM load never exceeds `4.0`.
2. **`L2-W2` (`L1-Calque-Steering`)**: Two-phase Control Barrier Function ($\theta_{\text{CBF}} = 0.55$) pairing **valid positive-contrast frames** (e.g., *make a decision* vs. spaced *do homework*, zero ungrammatical string exposure) inside the NMPH repulsion ceiling $a_{\text{comp}} \le 0.60$ (`#86` Condition C2), deferring late-stage `ASP-Calque` to consolidated items.
3. **`L2-W3` (`Adv-Slot-RT`)**: Maturity-gated ($\hat{C}_t \ge 0.40$) opacity-aware slot perturbation (internal tokens hard-locked to `0` on opaque idioms, honest `+0.8 s` novel-context reading tax) coupled to a causal `Prior-RT` EZ-Diffusion deadline ladder with non-punitive slow-pass interval capping (`1.25×`).
4. **Sprint-2 `MUPS-Router` + `Prod-FSRS + Domain-Isolated Active-Deck + Horizon Surge` (`Xiaoyang-L2-v2`)**: Replaces Sprint-1's rigid 5-mode waterfall (which burned 28.3% of time on `CMTF`, forced unconditional `18.5 s` `ASP`, and paid negative-ROI `0.920×` per-trial `2 s` rest) with a zero-oracle 4D observable deficit vector $(d_{\text{rec}}, d_{\text{prod}}, d_{\text{flex}}, d_{\text{calq}})$ maximizing weighted deficit reduction per billed second, explicitly billing **`+0.8 s`** directly from `remaining_sec` on slot-variant piggybacking (`#104` Condition C1), enforcing an upper calque guard ($d_{\text{calq}} \le 0.70$, Condition C3), applying domain-isolated unfluent caps (`C_comp = 72, C_idiom = 24`), and running a Days 24–30 pre-blackout refresh surge.

---

## 3. Four Model-Derived Propositions and Empirical Calibration Bridge

All four model-derived propositions are formulated in `docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md` and checked numerically in `code/theory/verify_l2_chunk_theory.py` (`numpy`, `scipy`; Exit 0, runtime `0.015 s`; output: `data/theory__l2_chunk_theory.json`). They represent closed-form consequences of the specified cognitive equations rather than empirical proofs about human brains.

### 3.1 Proposition 1: Optimal Chunk Length $L^* \in \{2, 3, 4\}$ (`L2-01` + Equal-Time Billing)

Balancing geometrically diminishing submodular PMI/MDL bond savings $B_{\text{sum}}(L;\tau) = \frac{1 - r_\tau^{L-1}}{1 - r_\tau}$ and non-compositional idiom gestalt $G_{\text{idiom}}(\tau)\sigma(6(L - L_{\text{core}} + 0.35))$ against Cowan's 4-slot WM survival $S_{\text{WM}}(L; K_{\text{WM}}) = \exp(-\lambda_{\text{WM}}\max(0, L - K_{\text{WM}})^{1.6})$ ($\lambda_{\text{WM}} = 0.34$) and 100%-billed trial time $T_{\text{trial}}(L) = 4.5 + 1.35 L\text{ s}$ yields the equal-time retention rate:

$$U_{\text{rate}}(L; \tau, K_{\text{WM}}) = 3600 \cdot \frac{V_{\text{enc}}(L; \tau)\,S_{\text{WM}}(L; K_{\text{WM}})\,\big(1 + \rho_{\text{cov}}(\tau) B_{\text{sum}}(L;\tau)\big)}{T_{\text{trial}}(L)}. \tag{3.1}$$

| Domain Class $\tau$ | $L^*$ ($K_{\text{WM}}=4$) | $U_{\text{rate}}(L^*)$ (/hr) | $U_{\text{rate}}(L=1)$ (/hr) | Gain vs. $L=1$ | $U_{\text{rate}}(L=7)$ (/hr) | Gain vs. $L=7$ | $U_{\text{rate}}(L=10)$ (/hr) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Transparent Collocation (*heavy rain*) | **`2`** | **`400.95`** | `270.77` | **`+48.08%`** | `35.55` | `+1027.85%` | `0.50` |
| Semi-Transparent Phrasal (*put up with*) | **`3`** | **`504.08`** | `172.38` | **`+192.42%`** | `52.59` | `+858.51%` | `0.75` |
| Opaque Idiom (*burn the midnight oil*) | **`4`** | **`684.96`** | `73.85` | **`+827.50%`** | `75.57` | `+806.39%` | `1.09` |

At $L = 7$ (`Overlong-Chunk-7tok`), $S_{\text{WM}}(7; 4) = \mathbf{0.1392}$ (86.1% survival loss). Removing both WM capacity and token time billing ($\lambda_{\text{WM}} = 0, t_{\text{tok}} = 0$) causes $L^*$ to diverge to $L = 10$, proving both constraints are jointly necessary.

### 3.2 Proposition 2: Slot Generalization vs. Frozen-Slot Rigidity Bifurcation (`L2-02`)

For slot-substitution Shannon entropy $H_{\text{slot}} = -\sum_{m=1}^K p_m \ln p_m$ ($K_{\text{eff}} = e^{H_{\text{slot}}}$), coupled frame-binding $B_{\text{frame}}$ and abstract slot-schema generalization $G_{\text{slot}}$ evolve via:

$$\frac{dB_{\text{frame}}}{dt} = \eta_B e^{-\gamma_s H_{\text{slot}}}(1 - B_{\text{frame}}) - \lambda_B B_{\text{frame}}, \qquad \frac{dG_{\text{slot}}}{dt} = \eta_G B_{\text{frame}}\sigma\!\big(k_H(H_{\text{slot}} - H_{\text{crit}})\big)(1 - G_{\text{slot}}) - \big(\lambda_G^{\text{freeze}} e^{-H_{\text{slot}}/0.28} + \mu_G\big) G_{\text{slot}}, \tag{3.2}$$

with $H_{\text{crit}} = \ln(2.5) = 0.9163\text{ nats}$. Steady-state analysis exposes three phases:
- **Phase I — Frozen-Slot Rigidity ($H < 0.7652\text{ nats}$)**: At $H = 0$, verbatim recall is high (`0.8404`), but novel-slot transfer collapses to **`0.1281`** (closely mirroring `Static-Chunk-FSRS6`'s Day-30 `Xfer = 12.72%` in Section 4).
- **Phase II — Productive Construction Band ($H \in [0.7652, 2.7398]\text{ nats}$, $K_{\text{eff}} \in [2.15, 15.48]$)**: Transfer peaks at **`H*_opt = 1.35 nats` (`K_eff = 3.86` $\approx 4$ fillers)** with **`R_xfer = 0.6600`** (**`+53.19 pp`** over frozen chunks).
- **Phase III — Premature Over-Scattering ($H > 2.74\text{ nats}$)**: At $H = 2.85\text{ nats}$, frame binding degrades to `0.6161` and transfer drops to `0.5393`.
- **Direct 32D Associative Weight-Matrix Simulation (24 equal trials)**: Frozen ($K=1$) yields `novel_slot_transfer = 0.1303`; Novice Over-Scatter ($K=12$) yields `0.2250`; Staged `PSER-Slot` ($K=1 \to K=4$) yields **`0.4198`** (**`3.22×`** Frozen, **`1.87×`** Scatter; `abstract_slot_weight = 0.4309`).

### 3.3 Proposition 3: L1–L2 Collocation Interference & NMPH Repulsion Bifurcation (`L2-03`)

Coupling L1 calque co-activation $a_{\text{L1}}(s) = \operatorname{clip}(u_{\text{contrast}} + 0.45 s, 0, 1)$ with non-monotonic plasticity (Ritvo et al., 2024; Guo/Wanjia et al., 2025) and maturity/truth-sealing gate $G_{\text{mat}} = \mathbb{I}(C_{\text{L2}} \ge 0.45 \land \mathbb{I}_{\text{seal}} = 1)$:

$$\frac{ds}{dt} = (1 - s)\,\Psi_{\text{LTP}}\big(a_{\text{L1}}(s)\big) - s\,G_{\text{mat}}\,G_B(b_{\text{contrast}})\,\Psi_{\text{LTD}}\big(a_{\text{L1}}(s)\big). \tag{3.3}$$

- **Moderate-band repulsion**: Peak differentiation occurs at **`a_L1* = 0.4490`** ($\Delta = -0.2090$), with exact LTD$\to$LTP crossover at **`a_flip = 0.6114`** (deriving the `a_comp <= 0.60` ceiling in `L2-P4` and `L2-W2` C2).
- **Saddle-node fossilization bifurcation (`u_SN* = 0.4926`)**: Spaced gated contrast ($u = 0.30, b = 0.85, G_{\text{mat}} = 1$) drives $s_0 = 0.55 \to \mathbf{0.0013}$ and cuts 14-day `Calque_Err` from `0.9723` (ungated novice, $31.4\times$ familiarity-vs-source decay asymmetry) to **`0.0894`** (**`-90.81%`**). Same-screen exposure ($u = 0.65 > u_{\text{SN}}^*$), passive bilingual glosses ($b = 0.05$), and ungated novices ($G_{\text{mat}} = 0$) all collapse to the fossilization trap ($s \to 1.0000$).

### 3.4 Proposition 4: Receptive–Productive Asymmetry & Wald/DDM Automaticity RT Transition (`L2-04`)

Coupling receptive recognition ($p_{\text{rec}}$) to timed Wald/DDM productive recall ($p_{\text{prod}}(\tau_{\text{dead}}) = p_{\text{prod}}^{\text{untimed}} \cdot F_{\text{Wald}}(\tau_{\text{dead}} - t_{\text{nd}}; \mu_{\text{dec}}, \lambda_{\text{dec}})$) with a serial $O(L) \to$ holistic $O(1)$ route gate $g_{\text{hol}}(B_{\text{chunk}}) = \sigma(12(B_{\text{chunk}} - 0.65))$:
- **Receptive-only passive practice**: `p_rec = 0.8840`, `p_prod(2.5 s) = 0.0759` (**`80.81 pp`** gap, `RT = 2.990 s`, `L1_fallback = 0.6608`).
- **`Prod-RT-Ladder` (12 gated sessions, `5.0 -> 3.5 -> 2.5 s`)**: `p_rec = 0.9860`, **`p_prod(2.5 s) = 0.9420`** (gap **`4.40 pp`**, `RT = 1.181 s`, `g_hol = 0.9734`, `L1_fallback = 0.0203`), collapsing length slope $\partial\text{RT}/\partial L$ across $L \in \{2, 3, 4\}$ from **`0.846 s/token`** (`2.159 / 3.005 / 3.851 s`) to **`0.046 s/token`** (`1.213 / 1.259 / 1.305 s`, **`-94.56%`**).
- **Negative control (premature `1.5 s` novice deadline)**: `p_prod = 0.0005`, `L1_fallback = 0.8018`.

### 3.5 Summary Bridge to Sprint-2 6-Corpus Empirical Calibration

Empirical auditing of Theorems 1–4 across 6 real human L2 corpora (`code/theory/verify_l2_empirical_calibration.py`, Exit 0, `0.425 s`; detailed fully in Paper 2) confirmed all four directional mechanisms while exposing four honest parameter deviations that were recalibrated:
1. **`OSF:75pwg` eye-tracking (`14,304` fixations)**: Confirmed `-13.50%` sub-additive collocation reading speedup (`564.0 ms` vs. `344.0 + 308.0 ms`) and `-43.63%` exposure `1 -> 5` fluency drop, but revealed passive reading is `3.15×` faster than Sprint-1's `1.35 s/tok` (`0.428 s/tok` mean) and `Summed_TRT` correlates negatively with recall (`r = -0.3251`) due to item-difficulty confounding. Splitting reading vs. production cost keeps $L^* \in \{3, 4\}$.
2. **`DV:NXEJ0Z` WM & longitudinal `T1 -> T4`**: Confirmed a `13.66×` learner dual-task WM penalty (`-17.91 pp` vs. `-1.31 pp` natives), but showed static $S_{\text{WM}}(L)$ (`RMSE = 0.5571`) misses an `-86.43%` longitudinal consolidation drop; dynamic $s_{\text{eff}}(L, B)$ slashes RMSE to `0.0210`.
3. **`OSF:renwd` (`540` rec/recall + `2,448` LDT)**: Confirmed `-27.31 pp` gap (`5.38×` RT ratio) and primed LDT fluency (`740 ms`), but showed Sprint-1's `2.5 s` oral deadline overstated untimed recall gaps (`80.81 pp` vs. `22.6–27.8 pp`) and understated typed recall RT by `~10×` (`29.60 s`). Dual-modality recalibration (`delta_theta_typed = 0.2402`) fits `OSF:renwd` (`RMSE = 0.0221`) and transfers zero-shot to `OSF:75pwg` (`6.15 pp` error).
4. **`Lang8-HSK` (`9,609` edits), `OSF:t7mj4` (`2,742` MWEs), & `DV:38OJR6` STAPLE 2020 (`16,500` prompts)**: Confirmed `96.73%` edit locality ($\le 4$ chars), `7.22×` opaque-MWE error ratio, and `70.5%` of unconstrained sentences exceeding Theorem 2's `2.74-nat` ceiling—while revealing that omissions (`40.50%`) + redundancies (`23.81%`) outnumber lexical substitutions (`34.92%`) and that familiarity (`r = -0.6060`) outperforms raw corpus PMI (`r = +0.1768`) for fluency.

---

## 4. Assumption-Consistency Bilingual Simulator and Equal-Time `M = 15` Benchmarks

### 4.1 Bilingual Simulator (`code/l2_sim/bilingual_world.py`)

`bilingual_world.py` (pure Python stdlib; `code/l2_sim/test_l2_sim.py` passes **`7/7` unit tests in `0.015 s`**) models `240` L2 lexical units (`120` transparent collocations, `60` semi-transparent phrasal verbs, `60` opaque idioms) across `M = 15` seeds (`101..115`, reported as `Mean` across seeds; per-seed standard deviations are small, `SD <= 0.6 pp` on all primary endpoints, and full `Mean ± SD` arrays are stored in `data/lab__l2_benchmark_s1.json`–`s3.json`) under a strictly enforced **`6.0 h` iso-time budget** (`720 s/day × 30 days`, followed by a 60-day zero-study blackout evaluated at Day 30, Day 60, and Day 90 over the **full 240-item denominator** where unstudied items score `0%`). Schedulers receive strictly sanitized `L2PublicObservation` records (zero latent trace leakage, `KC-L2-06`).

### 4.2 Sprint-1 Equal-Time Benchmark (`data/lab__l2_benchmark_s1.json`, `13.87 s`)

| Policy (`M = 15`, `5.92–5.98 h` billed) | D30 `R_rec / R_prod / Xfer / Calq` | D60 `R_rec / R_prod / Xfer / Calq` | D90 `R_rec / R_prod / Xfer / Calq` |
| :--- | :---: | :---: | :---: |
| `Isolated-Word-FSRS6` | `96.31 / 29.61 / 7.52 / 40.38%` | `52.30 / 4.76 / 1.93 / 61.13%` | `23.36 / 1.86 / 0.82 / 70.26%` |
| `Naive-Whole-Sentence-FSRS6` | `12.61 / 1.29 / 0.49 / 73.53%` | `10.98 / 1.17 / 0.44 / 74.13%` | `10.50 / 1.15 / 0.43 / 74.26%` |
| `Static-Chunk-FSRS6` | `94.40 / 50.89 / 12.72 / 23.23%` | `51.50 / 6.95 / 2.38 / 50.88%` | `23.28 / 2.15 / 0.89 / 65.88%` |
| `L2-P1-PSER-Slot` | `91.54 / 76.39 / 73.19 / 16.00%` | `48.57 / 11.10 / 19.65 / 45.65%` | `22.38 / 2.45 / 7.29 / 64.44%` |
| `L2-P2-ASP-Calque` | `92.45 / 55.59 / 13.90 / 18.12%` | `49.70 / 7.08 / 2.42 / 47.19%` | `22.76 / 2.20 / 0.91 / 64.09%` |
| `L2-P3-CMTF-Frame` | `93.80 / 44.67 / 51.73 / 29.49%` | `49.81 / 6.07 / 16.70 / 55.67%` | `22.66 / 2.01 / 7.17 / 68.09%` |
| `L2-P4-NMPH-MinimalPair` | `93.45 / 79.14 / 45.79 / 10.98%` | `51.83 / 11.52 / 11.14 / 40.21%` | `23.47 / 2.57 / 3.90 / 61.61%` |
| `L2-P5-Prod-RT-Ladder` | `86.95 / 82.77 / 50.75 / 12.04%` | `41.78 / 12.68 / 11.63 / 42.78%` | `20.31 / 2.48 / 3.90 / 63.49%` |
| **`Xiaoyang-L2-Core` (Sprint 1)** | `91.51 / 70.75 / 70.10 / 15.63%` | `48.53 / 9.81 / 18.92 / 44.69%` | `22.43 / 2.37 / 7.25 / 63.63%` |
| *Neg. Ctrl:* `ASP-Calque-Ungated` | `24.44 / 6.04 / 3.18 / 72.95%` | `14.79 / 1.59 / 1.31 / 75.82%` | `11.72 / 1.18 / 0.90 / 75.96%` |
| *Neg. Ctrl:* `Overlong-Chunk-7tok` | `18.31 / 1.62 / 0.67 / 71.46%` | `12.68 / 1.26 / 0.49 / 73.44%` | `11.16 / 1.17 / 0.45 / 74.01%` |
| *Neg. Ctrl:* `SameScreen-Confusable-Colloc` | `7.02 / 0.46 / 0.23 / 92.19%` | `8.40 / 0.71 / 0.30 / 85.87%` | `9.21 / 0.89 / 0.35 / 80.94%` |

Sprint 1 verified all three negative-control sensitivity checks (`Calque_Err = 71.46%–92.19%`, `R_prod <= 6.04%`) and showed `Xiaoyang-L2-Core` exceeds `Static-Chunk-FSRS6` on Day-90 `Xfer` (`+6.36 pp`, `8.1×`, `Mean ± SD`: `7.25 ± 0.14%` vs `0.89 ± 0.02%`), `Calque_Err` (`-2.25 pp`), and `R_prod` (`+0.22 pp`) while trading `-0.85 pp` raw `R_rec`. However, Sprint 1 honestly exposed two bottlenecks: (1) 5-mode budget dilution caused `Core` (`70.75%` D30 `R_prod`) to trail specialist `L2-P5` (`82.77%`); and (2) Day-90 `R_prod` compressed near `2.37%` after 60 unreviewed blackout days.

### 4.3 Sprint-2 `Xiaoyang-L2-v2` Ablation and Exact Dynamical Ceiling (`data/lab__l2_benchmark_s2.json`, `34.85 s`)

Evaluating the unmodified `bilingual_world.py` under `#104` Conditions C1–C4 establishes the **exact dynamical physical ceiling** (saturating all 240 items at Day 30 and stepping daily `step_sleep` through 60 blackout days): **Day 60** `R_rec = 64.85%, R_prod = 33.52%, Xfer = 41.68%, Calq = 26.37%`; **Day 90** `R_rec = 27.95%, R_prod = 3.98%, Xfer = 10.65%, Calq = 56.35%`.

#### Main `30d × 720s/d + 60d Blackout` (`6.0 h`, Full 240-Item Denominator)

| Policy (`M = 15`, unmodified `bilingual_world.py`) | D30 `R_rec / R_prod / Xfer / Calq` | D60 `R_rec / R_prod / Xfer / Calq` | D90 `R_rec / R_prod / Xfer / Calq` |
| :--- | :---: | :---: | :---: |
| `Static-Chunk-FSRS6` | `94.40 / 50.89 / 12.72 / 23.23%` | `51.50 / 6.95 / 2.38 / 50.88%` | `23.28 / 2.15 / 0.89 / 65.88%` |
| `Xiaoyang-L2-Core` (Sprint 1) | `91.51 / 70.75 / 70.10 / 15.63%` | `48.53 / 9.81 / 18.92 / 44.69%` | `22.43 / 2.37 / 7.25 / 63.63%` |
| `MUPS-Only` (No-Freeze, `+0.8sTax`) | `88.68 / 85.99 / 54.98 / 10.70%` | `43.35 / 13.72 / 12.97 / 41.16%` | `20.78 / 2.57 / 4.25 / 62.87%` |
| `Deck+Horizon-Only` | `74.56 / 67.35 / 63.24 / 24.23%` | `42.90 / 14.17 / 19.37 / 45.03%` | `20.55 / 2.52 / 5.99 / 63.71%` |
| **`Xiaoyang-L2-v2 (+0.8sTax, C1)`** | `83.03 / 79.90 / 56.65 / 16.18%` | `45.03 / 16.74 / 16.35 / 41.04%` | `21.29 / 2.75 / 4.85 / 62.59%` |
| `Xiaoyang-L2-v2 (0sTax, C1 ref)` | `85.78 / 83.09 / 58.99 / 14.04%` | `46.88 / 17.80 / 17.38 / 39.48%` | `21.89 / 2.84 / 5.13 / 62.01%` |
| `Xiaoyang-L2-v2-Ncap180` | `76.06 / 74.28 / 57.07 / 21.55%` | `44.87 / 17.97 / 18.16 / 42.10%` | `21.20 / 2.79 / 5.16 / 62.80%` |

#### Distributed `60d × 360s/d + 30d Blackout` Sensitivity Slice (Identical `6.0 h` Budget)

| Policy (`6.0 h` distributed over 60d) | D30 `R_rec / R_prod / Xfer / Calq` | D60 `R_rec / R_prod / Xfer / Calq` | D90 `R_rec / R_prod / Xfer / Calq` |
| :--- | :---: | :---: | :---: |
| `Static-Chunk-FSRS6` | `65.89 / 11.52 / 3.56 / 48.72%` | `86.16 / 26.05 / 6.93 / 34.41%` | `41.34 / 4.08 / 1.62 / 57.86%` |
| `Xiaoyang-L2-Core` (Sprint 1) | `60.42 / 19.17 / 18.66 / 42.54%` | `75.31 / 44.52 / 48.49 / 27.31%` | `36.05 / 5.75 / 12.68 / 53.11%` |
| **`Xiaoyang-L2-v2 (+0.8sTax, C1)`** | `51.47 / 44.89 / 26.70 / 41.40%` | `69.79 / 64.26 / 46.41 / 24.86%` | `33.11 / 8.45 / 9.92 / 50.78%` |
| `Xiaoyang-L2-v2-Ncap180` | `51.47 / 44.89 / 26.70 / 41.40%` | `68.19 / 64.72 / 48.45 / 26.33%` | `33.65 / 9.46 / 10.99 / 50.33%` |

#### Honest Performance Gains and Explicit Trade-Offs
1. **Budget dilution eliminated**: `MUPS-Only (+0.8sTax)` achieves Day-30 `R_prod = 85.99%` (beating specialist `L2-P5` `82.77%`) and `Calque_Err = 10.70%` (beating specialist `L2-P4` `10.98%`).
2. **Long-horizon productive retention substantially improved**: `Xiaoyang-L2-v2 (+0.8sTax)` lifts Day-60 `R_prod` by **`+6.93 pp` (`+70.6%`)** over Sprint-1 Core (`9.81% -> 16.74%`) and **`+9.79 pp` (`2.41×`)** over `Static-Chunk` (`6.95%`), reaching **`69.2%`** of the `3.98%` Day-90 dynamical ceiling (`2.75%`). Distributing the exact same `6.0 h` across 60 days triples Day-90 `R_prod` to **`8.45%`** (`9.46%` with `Ncap180`, **`2.07×–2.32×`** `Static-Chunk`'s `4.08%`).
3. **Honest `Xfer` and `R_rec` trade-offs**: Because `MUPS-Router` weights productive fluency (`w_prod = 0.40`) above slot flexibility (`w_flex = 0.24`), `Xiaoyang-L2-v2 (+0.8sTax)` trades away `Xfer` relative to Sprint-1 `Core` (`56.65%` vs. `70.10%` at D30; `4.85%` vs. `7.25%` at D90, though still **`5.45×`** `Static-Chunk`'s `0.89%`) and trades `-1.99 pp` raw `R_rec` at D90 (`21.29%` vs. `Static-Chunk` `23.28%`). Furthermore, billing the honest `+0.8 s` novel-slot reading tax (`#104` C1) costs `-3.19 pp` D30 `R_prod` and `-1.06 pp` D60 `R_prod` vs. unbilled `0sTax`, confirming the importance of `KC-L2-01` strict billing.

---

## 5. Single-File Offline Learning Application (`demo/lexichunk_l2_app.html` v3.0)

To demonstrate zero-server deployability without external APIs or rejected UI mechanisms, `demo/lexichunk_l2_app.html` (**v3.0**: `172 KB` on disk / `175.2 KB` logical, **`4,335` lines**, `0` external URLs, `node --check` 0 syntax errors, `70/70` DOM IDs verified) embeds the `XiaoyangL2Kernel`:
- **Curated CC-BY-4.0 Starter Deck (`120` items, A2–C1)**: Expanded from 24 to **120 authentic English items** sourced from EnglishCue (`40` transparent collocations + `40` semi-transparent phrasal verbs + `40` opaque idioms; `A2: 34, B1: 42, B2: 33, C1: 11`; all `2–4` tokens, all external URLs stripped), with live CEFR filter buttons (`ALL / A2 / B1 / B2 / C1`) and domain-isolated `opaqueActiveDeckCap = 30`.
- **Full Paradigm Pipeline & `ASP-SyntaxEdit`**: `S0_HOLISTIC_FIRST` ($L \le 4$ Cowan trim) $\to$ `L2_P1_PSER_SLOT` / `L2_P4_NMPH_MINPAIR` ($a_{\text{comp}} \le 0.60$) / maturity-gated `L2_P2_ASP_CALQUE` + **`L2_P2B_ASP_SYNTAX_EDIT`** (missing-function-word omission & redundant-word insertion bug-hunting with ~30% clean native controls, lifetime lure lock, and **8-second billed truth seal**) / `L2_P5_PROD_RT_LADDER` (`performance.now()`, `1.2 + 0.65 L + 0.14 * chars` s) / `L2_W1_SIMPLEX_IDIOM` + amortized `18 s` waking rest.
- **Browser-Native `Web Speech API` Pronunciation & Dictation**: `window.speechSynthesis` controller (`en-US`/`en-GB`, `0.7×–1.3×` rate), one-click playback, `Dictation Mode` (auto-speaks chunk while hiding text skeleton during timed `L2-P5` typing), and graceful text-only degradation when no speech engine is available.
- **Offline Data Portability & Causal Telemetry**: CSV/TSV import, `localStorage` persistence, JSON round-trip export/import, and live causal v4.1 EB + Platt metrics (`Brier`, `LogLoss`, `ECE`, `RMSE(bins)`, `R_rec`, `R_prod`, `Calque_Err`).

## 5.5 Sprint-3 Pareto Theory (`PMP` & `KKT`) and `Xiaoyang-L2-v3` Benchmark

Sprint-3 addressed the Sprint-2 Production–Transfer tradeoff and the `64.31%` omission/redundancy error share discovered in `Lang8-HSK`:

1. **Pontryagin Phase-Switching & `KKT` 3-Class `ASP-SyntaxEdit*` (`data/theory__l2_pareto_and_syntax_edit.json`, `0.046 s`, `ALL_PASS`)**:
   - **Optimal Switching Time**: Under `6.0 h` equal-time budget (`240` items, `15.0 s` PSER vs `15.3 s` Prod incl. `+0.8 s` slot tax), front-loading `PSER-Slot` and switching to `Prod-RT-Ladder` at **`t_switch* = 18.0 d`** (`60% / 40%`) achieves `D30Xfer × D60Rprod` Pareto hypervolume **`0.04456`** vs static mixture **`0.03950` (`+12.80%`)** vs reverse `Prod → PSER` **`0.03370` (`+32.22%`)**.
   - **KKT Optimal Lure Allocation (`q_native = 0.30`, safety ceiling `tau_safe = 0.032`)**: **`q_omit = 0.3151` (`45.0%` of lures), `q_sub = 0.2209` (`31.6%`), `q_red = 0.1640` (`23.4%`)** achieves **`61.48%`** Lang8-weighted suppression at `false_belief_risk = 0.0320` (**`+28.75 pp`** suppression and **`-48.05%`** false-belief risk vs Sprint-1 substitution-only `0.3273 / 0.0616`; negative controls: zero-native `0.2657`, ungated novice `0.2080`).

2. **`Xiaoyang-L2-v3` (`data/lab__l2_benchmark_s3.json`, `M=15`, `6.0 h`, direct `+0.8 s` slot tax, C1/C3/C4 enforced)**:

| Policy | D30 Cov | `P4` Calls | D30 `R_prod / Xfer / Calq` | D60 `R_prod / Xfer` | D90 `R_prod / Xfer` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Isolated-Word-FSRS6` | `240.0/240` | `0.0` | `29.61 / 7.52 / 40.38%` | `4.76 / 1.93%` | `1.86 / 0.82%` |
| `Static-Chunk-FSRS6` | `240.0/240` | `0.0` | `50.89 / 12.72 / 23.23%` | `6.95 / 2.38%` | `2.15 / 0.89%` |
| `Xiaoyang-L2-Core (S1)` | `240.0/240` | `196.9` | `70.75 / 70.10 / 15.63%` | `9.81 / 18.92%` | `2.37 / 7.25%` |
| `Xiaoyang-L2-v2 (+0.8sTax)` | `208.8/240` | `1.5` | `79.90 / 56.65 / 16.18%` | **`16.74`** / `16.35%` | **`2.75`** / `4.85%` |
| `MUPS-v3-FixedWeights-Only` | `240.0/240` | `0.0` | `89.83 / 56.22 / 8.98%` | `14.34 / 13.14%` | `2.63 / 4.29%` |
| **`Xiaoyang-L2-v3 (+0.8sTax)`** | **`240.0/240`** | **`413.1`** | **`85.05 / 64.21 / 9.46%`** | `14.35 / 16.97%` | `2.71 / 5.65%` |
| *3 Neg. Controls (`Ungated/7tok/SameScr`)* | `240.0/240` | `0.0` | `6.04 / 1.62 / 0.46%` (`R_prod`) | `1.59 / 1.26 / 0.71%` | `1.18 / 1.17 / 0.89%` |

- `Xiaoyang-L2-v3` restores **100% `240/240` coverage** (mode counts: `l2_p1_pser_slot = 235.3`, `l2_p4_nmph_minimal_pair = 413.1`, `l2_p5_prod_rt_ladder = 493.4`, `static_chunk = 247.9`) and improves `+7.56 pp` D30 `Xfer`, `+5.15 pp` D30 `R_prod`, and `-6.72 pp` D30 `Calq` (`9.46%`) over `v2`, while honestly falling **`-3.79 pp`** short of the nominal `68%` D30 `Xfer` target (`64.21%`) and **`-1.15 pp`** short of `15.5%` D60 `R_prod` (`14.35%`)—quantifying the irreducible **Coverage vs. Depth Pareto Frontier** under a fixed `6.0 h / 240-item` budget.

---

## 6. Limitations, Untested Scopes, and Known Vulnerabilities

1. **Simulation-Only Intervention Gains Require Human RCT Validation**: All paradigm comparisons (`Xiaoyang-L2-v2` vs. `Static-Chunk-FSRS6`) are derived from `bilingual_world.py`. Passive human L2 corpora (evaluated in Paper 2) validate predictability and parameter scales, but interactive intervention effects of `PSER-Slot`, `ASP-Calque`, and `Prod-RT-Ladder` require controlled human RCTs.
2. **Productive-vs.-Transfer Pareto Frontier in `MUPS-Router`**: `Xiaoyang-L2-v2` improved Day-60 `R_prod` by `+6.93 pp` at the cost of `-13.45 pp` Day-30 `Xfer` (`-2.40 pp` Day-90 `Xfer`) compared to Sprint-1 `Core`. Learner-goal-conditioned Pareto weighting (`w_prod` vs. `w_flex`) remains to be tuned for communicative vs. exam-focused curricula.
3. **Omission and Redundancy Errors Beyond Substitution Calques**: Sprint-2 empirical auditing of `Lang8-HSK` (`9,609` real edits) showed that omissions (`40.50%`) and redundancies (`23.81%`) outnumber lexical substitution calques (`34.92%`). Current `bilingual_world.py` models L1 interference primarily as a scalar calque trace rather than separate omission/redundancy error channels.
4. **Steep Blackout Productive Decay Ceiling**: Under unmodified `bilingual_world.py`, 60 consecutive unreviewed days enforce a `3.98%` physical ceiling on Day-90 `R_prod` across 240 items, confirming that spaced maintenance (as shown in the `60d × 360s/d` distributed slice and Paper 2's 365-day `L2-C4` study) is structurally necessary for long-term L2 production.
5. **Single-L1 Calibration Scope**: Current empirical error and WM parameters are primarily anchored to L1-Chinese/L2-English and L1-English/L2-Chinese corpora (`DV:NXEJ0Z`, `Lang8-HSK`, `OSF:renwd`, `OSF:75pwg`); typologically closer cognate pairs (e.g., Spanish–English) exhibit positive L1 transfer that may shift `L2-03` thresholds.

---

## References

- Boers, F., Demecheleer, M., Coxhead, A., & Webb, S. (2014). Gauging the effects of exercises on verb–noun collocations. *Language Teaching Research*, 18(1), 54–74.
- Conklin, K., & Schmitt, N. (2008). Formulaic sequences: Are they processed more quickly than nonformulaic language by native and nonnative speakers? *Applied Linguistics*, 29(1), 72–89.
- Cowan, N. (2001). The magical number 4 in short-term memory: A reconsideration of mental storage capacity. *Behavioral and Brain Sciences*, 24(1), 87–114.
- Cowan, N. (2010). The magical mystery four: How is working memory capacity limited, and why? *Current Directions in Psychological Science*, 19(1), 51–57.
- Flesch, T., Nagy, D. G., Saxe, A., & Summerfield, C. (2023). Modelling continual learning in humans with Hebbian context gating and exponentially decaying task signals. *PLOS Computational Biology*, 19(1), e1010808.
- Li, J., & Lei, L. (2022). Explicit instruction of multiword expressions: A meta-analysis ($d = 1.415$). *Language Teaching Research* / *System*.
- Nakata, T., & Elgort, I. (2021). Effects of spacing on contextual vocabulary learning: Spacing facilitates the acquisition of explicit, but not tacit, vocabulary knowledge. *Second Language Research*, 37(2), 233–260.
- Nation, I. S. P. (2013). *Learning Vocabulary in Another Language* (2nd ed.). Cambridge University Press.
- Ritvo, V. J. H., Nguyen, A., Turk-Browne, N. B., & Norman, K. A. (2024). Nonmonotonic plasticity: How memory retrieval drives learning. *eLife*, 12, RP88608.
- Siyanova-Chanturia, A., Conklin, K., & Schmitt, N. (2011). Adding more fuel to the fire: An eye-tracking study of idiom processing by native and non-native speakers. *Second Language Research*, 27(2), 251–272.
- Uchihara, T., Webb, S., & Yanagisawa, A. (2019). The effects of repetition on incidental vocabulary learning: A meta-analysis of correlational studies. *Language Learning*, 69(3), 559–599.
- Wanjia, G., Favila, S. E., Kim, G., Molitor, R. J., & Kuhl, B. A. (2021). Abrupt hippocampal remapping signals resolution of memory interference. *Nature Communications*, 12, 4816.
- Yanagisawa, A., & Webb, S. (2021). Involvement Load Hypothesis plus: Creating an improved predictive model of incidental vocabulary learning. *Studies in Second Language Acquisition*, 43(5), 1279–1308.
