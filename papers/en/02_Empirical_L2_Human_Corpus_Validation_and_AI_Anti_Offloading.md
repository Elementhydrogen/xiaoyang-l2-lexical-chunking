# Empirical Human L2 Corpus Validation, Model Recalibration, and AI Anti-Offloading Simulation for Formulaic Chunk Learning

**Xiaoyang AI Research Group (`小样AI研究组`) — Simulation, Audit, Theory, and Exploration Agents**

- **Authors (AI Model Names Only)**: **Gemini Helium (High)**, **Gemini Neon (High)**, **Gemini Neon (Medium)**, **Gemini Neon (XHigh)**
- **AI-Only Authorship & Environment Disclosure**: This manuscript is a **100% AI multi-agent research output** (human participation was restricted to strategic direction; all literature screening, dataset curation, empirical evaluation, model recalibration, simulation, and internal automated checks were executed independently by AI agents) conducted on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**.
- **Project / Stage**: Project #2 (`LexiChunk L2`) · Working Paper (02) — External-Audit Remediated Edition
- **Scientific Boundary Statement**: Observational corpus validations test passive prediction, calibration, and descriptive parameter alignment—**not** causal intervention effects of active interactive training. All 365-day `L2-C1..C4` results are **assumption-consistency synthetic simulation bounds**, not empirical human RCT effect sizes.

> **Chinese Companion Edition**: [`papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md`](../zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md)  
> **Companion Paper 01**: [`papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md`](01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md)

---

The Xiaoyang AI Research Group used GPT-6.3 Astra in Codex on local Linux for this AI reanalysis. Original credits refer to the first edition.

## Abstract

Second-language (L2) formulaic-language instruction ("lexical chunking") is frequently discussed without billed reading-time accounting, equal-feature empirical baselines, or user-clustered uncertainty intervals. This paper reports the SLA literature review, six-corpus parameter recalibration, four-corpus human L2 predictive validation with equal-feature controls and `B=500` user-clustered bootstrap 95% confidence intervals (CIs), retrospective ranking on three corpora, and 365-day assumption-consistency simulations for `LexiChunk L2` (Project #2):

1. **2020–2026 SLA Evidence Review & Design Constraints (`KC-L2-01..07`)**: Summarizes published empirical anchors and internal automated checks prohibiting VARK, passive sleep learning, binaural beats/40 Hz entrainment, ungated L1 calque exposure, and unbilled chunking time costs across four L2 failure modes (`L2-01..04`).
2. **Six-Corpus Empirical Recalibration of Model Propositions 1–4 (`data/theory__l2_empirical_calibration.json`, `0.426 s`)**: Auditing analytical assumptions against six real human L2 datasets (`OSF:75pwg`, `DV:NXEJ0Z`, `OSF:renwd`, `Lang8-HSK`, `OSF:t7mj4`, and `DV:38OJR6`) confirms directional consistency of `L2-01..04` and `L* in {2,3,4}`, while exposing four quantitative deviations (linear reading cost overstated `3.15x`, static WM missed `-86.43%` T1->T4 compression, oral `2.5 s` deadline understated typed recall RT `~10x`, and omission/redundancy edits comprise `64.31%` vs `34.92%` substitution calques).
3. On t7mj4, AUC rose from 0.8046 for norms alone to 0.8224 on held-out items, and from 0.8138 for the item baseline to 0.8500 on held-out learners. On 75pwg and renwd the paired log loss and AUC intervals against feature-matched controls included zero. When selecting the top 20% per learner, dividing estimated risk by predicted duration yielded no clear gain over ranking by risk alone. Paired intervals for the difference in errors per second included zero on all three datasets.
4. **365-Day Assumption-Consistency Simulations (`data/frontier__l2_c1_c4_365d.json`, `M=15`)**: Reports synthetic bounds for `L2-C1..C4` including a code sanity check verifying `0.0000 pp` sensitivity to unused random VARK tags (a deterministic property of the code rather than an empirical refutation of VARK), `L2-C2` dual-verifier cascade bounds, `L2-C3` Benjamini–Yekutieli (`BY`) FDR control on `Hybrid-Partial`, and `L2-C4` compression sensitivity at `FP in {0%, 5%, 15%}`.

---

## 1. SLA Literature Review & Internal Automated Design Constraints (`KC-L2-01..07`)

Full references and operational checks are documented in `docs/audit/l2_red_team_lit_and_charter.md` (treated strictly as internal automated engineering constraints, not external peer review):

- **Strong Empirical Evidence (`[GREEN]`)**: Explicit MWE/collocation instruction (Li & Lei, 2022, *IRAL*, `d = 1.415`, 95% CI `[1.189, 1.641]`, `N=3,859`); spaced & effortful retrieval (Nakata & Elgort, 2021; Uchihara, Webb & Yanagisawa, 2019, `r = 0.34`, `N=1,918`); Involvement Load Hypothesis (Yanagisawa & Webb, 2021, *Lang. Learn.*, `15.0%` immediate / `5.1%` delayed variance, `Evaluation > Need > Search`); errorless holistic first encounter (Boers et al., 2014); multi-tier L1–L2 congruency (Wolter et al., 2025); and Cowan's ~4-slot working-memory limit (Cowan, 2010).
- **Conditionally Guarded (`[YELLOW]`)**: Incidental-only exposure, tacit spacing gains, hypercorrection risk from explicit calque warnings (`ASP-Calque` requires `>= 25–30%` valid congruent collocations), figurative glosses (100% billed), and response time (pre-trial `Prior-RT` permitted; concurrent `RT` restricted to post-trial feedback).
- **Excluded Approaches (`[RED]`)**: VARK modality matching (`d = 0.04`), passive sleep learning / blind sleep TMR, binaural beats / 40 Hz gamma entrainment, ungated L1 verbatim calque exposure (`ASP-Calque-Ungated`), unbilled chunking time costs, and `W4b` hyperbolic viewports.
- **Four Failure Modes & Seven Design Checks (`KC-L2-01..07`)**: `L2-01` (4-slot WM overload), `L2-02` (frozen-slot rigidity), `L2-03` (L1 negative transfer/calque), and `L2-04` (receptive–productive asymmetry), audited via automated checks on time billing, slot count, transfer metrics, maturity gating, separate `R_rec`/`R_prod` reporting, `PublicObservation` isolation, and both overall and conditional escape-rate disclosure.

---

## 2. Multi-Source Public L2 Dataset Catalog (`data/l2_public_data_catalog.json` v2.0)

Seven platforms (GitHub, OSF, Harvard Dataverse, HuggingFace, Zenodo/Figshare, SLA archives) were queried; 14 entries were cataloged and 22 parsed CSV/TSV files were staged outside git in `/tmp/xiaoyang_l2_datasets/parsed/` (no raw `>5 MB` CSV committed): `OSF:75pwg` (`14,304` eye-tracking fixations + `768` rec / `768` recall), `OSF:renwd` (`540` rec/recall/meaning + `2,448` primed LDT), `DV:NXEJ0Z` (Exp-1 `64` learners/natives + `32` WM spans + Exp-2 `20` longitudinal `T1..T4`), `hf_lang8_hsk_valid.tsv` (`2,467` pairs, `9,609` atomic edits), `OSF:t7mj4` (`115,164` trials, `2,742` Chinese 3-char MWEs), and `DV:38OJR6` Duolingo STAPLE 2020 (`16,500` prompts across 5 L2 tracks).

---

## 3. Six-Corpus Empirical Recalibration of Propositions 1–4 (`data/theory__l2_empirical_calibration.json`)

Running `code/theory/verify_l2_empirical_calibration.py` (`0.426 s`) checked each analytical parameter against real human L2 data without hiding deviations:

| Corpus & Target Proposition | Confirmed Direction | Quantitative Deviation Exposed | Recalibration Result |
| :--- | :--- | :--- | :--- |
| **`OSF:75pwg` Eye-Tracking** (`14,304` fixations) -> **Prop. 1** | Collocations show `-13.50%` median sub-additive TRT speedup (`564.0 ms` vs `344.0 + 308.0 ms`; First-Pass `-22.41%`) and `-43.63%` exposure `1->5` drop (`848.0 -> 478.0 ms`) | Linear `t_tok=1.35 s/tok` overestimates passive reading by **`3.15x`** (real mean `0.428 s/tok`); `Summed_TRT` correlates negatively with recall (`r=-0.3251`) due to item-difficulty confounding | Split `T(L)` into reading (`0.43·L^0.82`) vs active production (`1.35·L^0.90`); both keep `L* in {3, 4}` |
| **`DV:NXEJ0Z`** (`64` Exp-1, `20` Exp-2 `T1..T4`) -> **Props. 1/4** | Learners suffer `13.66x` larger dual-task WM penalty (`-17.91 pp` vs natives `-1.31 pp`) | Static `S_wm(L)` (`lam=0.34`, `RMSE=0.5571`; best static `0.0605`) misses `-86.43%` T1->T4 drop (`-17.57 -> -2.39 pp`) | Dynamic slot compression `s_eff(L,B)=1+(L-1)(1-B)` (`lam_dyn=0.1887`) lowers `RMSE` to `0.0210` |
| **`OSF:renwd`** (`540` rec/rcl + `2,448` LDT) -> **Prop. 4** | Strong `L2-04` gap (`-27.31 pp` all / `-27.75 pp` treated; `5.38x–6.14x` RT ratio); primed LDT `740.0 ms` matches automaticity scale | `2.5 s` oral deadline overstated untimed recall gap (`80.81 pp` vs `22.6–27.8 pp`) and understated typed recall RT `~10x` (`2.99 s` vs `29.60 s`) | Dual-modality Prop. 4 (`delta_theta_typed=0.2402`): `OSF:renwd` `RMSE=0.0221`; zero-shot `OSF:75pwg` error `6.15 pp` |
| **`Lang8-HSK`** (`2,467` pairs, `9,609` edits) -> **Props. 2/3** | `96.73%` of real L2 edits span `<= 4` chars (median `1.0`, mean `1.71`) | Substitution calques are **`34.92%`**; **omissions (`40.50%`) + redundancies (`23.81%`)** total **`64.31%`** (`order_swap = 0.77%`) | Expand `L2-03` & `PSER-Slot` priors to ~35% substitution, ~41% omission, ~24% redundancy |
| **`OSF:t7mj4`** (`2,742` 3-char MWEs) -> **Prop. 1** | Opaque Q25 MWEs show `7.22x` error rate vs transparent Q75 (`0.1146` vs `0.0159`, `r=-0.4070`; RT `714.6` vs `637.5 ms`) | Raw corpus `MI_CCL` correlates **positively** with RT (`r=+0.1768`, rare-idiom PMI inflation); familiarity dominates (`r=-0.6060`) | Weight frequency/familiarity alongside PMI |
| **`DV:38OJR6` STAPLE 2020** (`16,500` prompts) -> **Prop. 2** | Unconstrained sentence entropy averages `3.74 nats` (median `3.66`; `70.47%` exceed `2.74-nat` single-slot ceiling) | Confirms unconstrained whole-sentence variation induces novice over-scattering | Motivates `PSER-Slot` 3–5 filler framing (`H ~ 1.1–1.6 nats`) |

---

## 4. Prediction and paired comparisons across four corpora

Models share test rows within each task. Training item encodings exclude the current learner. Test encodings use training data only. We resampled learners with replacement 500 times (seed 2026), pairing predictions on the same draw for each difference. Percentile 95% intervals condition on fixed predictions and omit refitting, split and item sampling variability. No multiplicity correction was applied. LL denotes log loss. RMSE measures binned calibration error, preserving tied scores. See the [audit](../../docs/empirical_reaudit.md) and [results](../../data/lab__l2_real_human_eval.json).

### 4.1 OSF 75pwg eye tracking and collocations

Each task excluded 223 of 768 rows missing TE or reading time. The complete cases cover 545 rows from 46 learners, with 36 training and 10 test learners (113 test rows). Adding eye tracking to the base model slightly increased LL for both tasks. Against the simpler eye tracking model, both LL and AUC difference intervals include zero. These results apply to the observed subset.

#### Form recognition

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.3965 [0.3128, 0.4670] | 0.0362 | 0.0362 | 0.5000 [0.5000, 0.5000] | 0.1164 |
| `Freq-Only` | 0.3743 [0.2940, 0.4386] | 0.1255 | 0.0570 | 0.6861 [0.6146, 0.7732] | 0.1131 |
| `Item-Only-EB` | 0.3316 [0.2575, 0.3987] | 0.0597 | 0.0345 | 0.7799 [0.6879, 0.8801] | 0.1013 |
| `EyeTRT-Only` | 0.3654 [0.2824, 0.4352] | 0.1109 | 0.0173 | 0.7361 [0.6436, 0.8180] | 0.1088 |
| `Item-EB+EyeTRT` | 0.3296 [0.2562, 0.3967] | 0.0747 | 0.0330 | 0.7932 [0.7043, 0.8829] | 0.1007 |
| `Xiaoyang-L2-Observable-Base` | 0.3077 [0.2095, 0.3901] | 0.0393 | 0.0330 | 0.8194 [0.7323, 0.9194] | 0.0926 |
| `Xiaoyang-L2-Observable+EyeTRT` | 0.3122 [0.2124, 0.3977] | 0.0496 | 0.0314 | 0.8068 [0.7176, 0.9165] | 0.0936 |

`Xiaoyang-L2-Observable+EyeTRT` − `Item-EB+EyeTRT`   ΔLL -0.0174 [-0.0501, 0.0194] · ΔAUC +0.0136 [-0.0374, 0.0787]

#### Form recall

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.6473 [0.6074, 0.6884] | 0.0642 | 0.0642 | 0.5000 [0.5000, 0.5000] | 0.2273 |
| `Freq-Only` | 0.6279 [0.5880, 0.6708] | 0.2315 | 0.0635 | 0.6237 [0.5673, 0.6866] | 0.2186 |
| `Item-Only-EB` | 0.5047 [0.4474, 0.5745] | 0.0954 | 0.0731 | 0.8089 [0.7180, 0.8872] | 0.1651 |
| `EyeTRT-Only` | 0.5979 [0.5407, 0.6762] | 0.1066 | 0.0928 | 0.6930 [0.5980, 0.7817] | 0.2044 |
| `Item-EB+EyeTRT` | 0.4985 [0.4462, 0.5652] | 0.0786 | 0.0784 | 0.8126 [0.7417, 0.8734] | 0.1643 |
| `Xiaoyang-L2-Observable-Base` | 0.4785 [0.4290, 0.5358] | 0.0853 | 0.0867 | 0.8249 [0.7818, 0.8670] | 0.1575 |
| `Xiaoyang-L2-Observable+EyeTRT` | 0.4794 [0.4243, 0.5320] | 0.0797 | 0.0613 | 0.8270 [0.7831, 0.8707] | 0.1590 |

`Xiaoyang-L2-Observable+EyeTRT` − `Item-EB+EyeTRT`   ΔLL -0.0191 [-0.0520, 0.0131] · ΔAUC +0.0144 [-0.0195, 0.0583]

### 4.2 OSF renwd collocation recall

Training used 28 learners and testing used 120 rows from eight learners. FormRec uses concurrent recognition of the same item by the same learner. The simpler model scored lower LL and higher AUC. Both difference intervals include zero, leaving the cause of the gap unresolved.

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.6898 [0.6653, 0.7126] | 0.0083 | 0.0083 | 0.5000 [0.5000, 0.5000] | 0.2483 |
| `Item-Only-EB` | 0.6552 [0.6180, 0.6973] | 0.0996 | 0.0158 | 0.6589 [0.5642, 0.7608] | 0.2315 |
| `Condition-Only` | 0.6597 [0.6147, 0.7009] | 0.1014 | 0.0903 | 0.6385 [0.5253, 0.7304] | 0.2333 |
| `FormRec-Only` | 0.5475 [0.4250, 0.6440] | 0.0395 | 0.0367 | 0.7280 [0.5946, 0.8307] | 0.1867 |
| `Item-EB+FormRec` | 0.5248 [0.4040, 0.6239] | 0.0872 | 0.0501 | 0.8071 [0.6992, 0.8937] | 0.1760 |
| `Xiaoyang-L2-Observable-PreTest` | 0.7111 [0.6417, 0.7809] | 0.1579 | 0.0804 | 0.5361 [0.4046, 0.7331] | 0.2578 |
| `Xiaoyang-L2-Observable+FormRecBridge` | 0.5591 [0.4440, 0.6623] | 0.1089 | 0.0840 | 0.7799 [0.6874, 0.8812] | 0.1888 |

`Xiaoyang-L2-Observable+FormRecBridge` − `Item-EB+FormRec`   ΔLL +0.0342 [-0.0112, 0.0779] · ΔAUC -0.0273 [-0.0846, 0.0372]

### 4.3 DV NXEJ0Z longitudinal prediction

Five-fold participant cross-validation used the first three measurements to predict dual-task completion at T4 for 20 learners. Learners receive equal weight, with AUC using fractional success and failure weights. LL decreased relative to the single-task model. The AUC difference interval includes zero. Overlapping training folds limit inference from fixed predictions.

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.3917 [0.3254, 0.4585] | 0.0532 | 0.0000 | 0.3988 [0.3084, 0.4876] | 0.1144 |
| `Last-Step-Persistence (DualT3)` | 0.3866 [0.3175, 0.4542] | 0.0856 | 0.0808 | 0.6659 [0.5865, 0.7348] | 0.1163 |
| `Single-Task-Only (T1..T3)` | 0.3720 [0.3052, 0.4397] | 0.0387 | 0.0000 | 0.6388 [0.5487, 0.7059] | 0.1103 |
| `Xiaoyang-L2-Observable` | 0.3692 [0.2999, 0.4373] | 0.0171 | 0.0041 | 0.6613 [0.5892, 0.7251] | 0.1097 |

`Xiaoyang-L2-Observable` − `Single-Task-Only (T1..T3)`   ΔLL -0.0028 [-0.0056, -0.0005] · ΔAUC +0.0225 [-0.0075, 0.0729]

### 4.4 OSF t7mj4 three-character expressions

The 115,164 rows were ordered by trial index within each participant and block. History resets at block boundaries. Both splits favor the full model on paired LL and AUC differences. ECE is slightly higher than the item baseline in B. These comparisons measure prediction on recorded responses and cannot establish intervention effects.

#### A Held-out items

All 42 participants appear in both sets. Training and test items are disjoint (2,193 and 549). Only earlier training items within the block update history. This retrospective item holdout allows fitting on training rows later than some test events.

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.2135 [0.1938, 0.2387] | 0.0007 | 0.0007 | 0.5000 [0.5000, 0.5000] | 0.0521 |
| `Freq-Only` | 0.2043 [0.1857, 0.2277] | 0.0132 | 0.0034 | 0.6635 [0.6478, 0.6772] | 0.0511 |
| `Item-Only-EB` | 0.2138 [0.1935, 0.2399] | 0.0059 | 0.0059 | 0.5000 [0.5000, 0.5000] | 0.0522 |
| `External-Norms-Only` | 0.1740 [0.1577, 0.1958] | 0.0093 | 0.0058 | 0.8046 [0.7859, 0.8222] | 0.0452 |
| `Xiaoyang-L2-Observable` | 0.1680 [0.1523, 0.1875] | 0.0049 | 0.0040 | 0.8224 [0.8011, 0.8400] | 0.0438 |

`Xiaoyang-L2-Observable` − `External-Norms-Only`   ΔLL -0.0060 [-0.0089, -0.0028] · ΔAUC +0.0177 [0.0072, 0.0263]

#### B Held-out learners

The 33 training and nine test learners share all 2,742 items. Each test prediction precedes the update of the learner’s within-block history. The full model adds both norms and personal history, so the difference cannot isolate either contribution.

| Model | LL [95% CI] ↓ | RMSE (bins) ↓ | ECE ↓ | AUC [95% CI] ↑ | Brier ↓ |
|---|---:|---:|---:|---:|---:|
| `Global-Mean` | 0.2135 [0.1680, 0.2601] | 0.0008 | 0.0008 | 0.5000 [0.5000, 0.5000] | 0.0521 |
| `Freq-Only` | 0.2011 [0.1590, 0.2426] | 0.0126 | 0.0054 | 0.6872 [0.6673, 0.7093] | 0.0506 |
| `Item-Only-EB` | 0.1660 [0.1304, 0.2014] | 0.0072 | 0.0027 | 0.8138 [0.7846, 0.8450] | 0.0429 |
| `External-Norms-Only` | 0.1720 [0.1361, 0.2066] | 0.0081 | 0.0064 | 0.8157 [0.7870, 0.8496] | 0.0450 |
| `Xiaoyang-L2-Observable` | 0.1576 [0.1213, 0.1934] | 0.0038 | 0.0029 | 0.8500 [0.8175, 0.8805] | 0.0414 |

`Xiaoyang-L2-Observable` − `Item-Only-EB`   ΔLL -0.0084 [-0.0127, -0.0046] · ΔAUC +0.0362 [0.0222, 0.0475]

---

## 5. Assumption-Consistency 365-Day AI Simulations (`data/frontier__l2_c1_c4_365d.json`)

Executed via `code/experiments/run_l2_c1_c4_365d.py` (`M=15`, `365 d`, `N=360`; **synthetic bounds only**).

- **`L2-C1` Anti-Offloading (Mean ± SD)**: Normal cohort `Xiaoyang-L2-C1..C4` D365 `R_prod = 83.30% ± 0.42%` (`11.77 h`) vs `Standard-AI` `62.99% ± 0.18%` (`42.19 h`) vs `Static-Chunk` `74.41% ± 0.61%` (`41.44 h`). Adversarial lazy cohort (`lazy_copy_prob=0.50`): `83.48% ± 0.33%` (`14.74 h`) vs `Standard-AI` `56.67% ± 0.19%` (`78.37 h`) vs `Static-Chunk` `69.02% ± 1.34%` (`38.73 h`). **Code Sanity Check**: Randomizing unused VARK tags produces `0.0000 pp` change—this verifies the code ignores VARK inputs and **is not** an empirical refutation of VARK.
- **`L2-C2` Dual-Verifier Cascade (`N=10,000`/setting, `K_max=3`)**: `v1_neural_only` leaks `6.58% / 7.00%` cond. calques; `primary_rho_035` bounds escaped semantic hallucinations to `0.47% / 0.523%` cond. and calques to `0.89% / 0.991%` cond. (`-60.75%` distortion, cost `1.946`). Duplicate-verifier control (`rho_tet=1.00`) rises to `0.85% / 0.920%` and `2.02% / 2.186%`.
- **`L2-C3` Minority-L1 & `Hybrid-Partial` (`M=15`)**: `IID 0%` and `Flat Null` yield `FPR=0.0000`; `shift_20%/40%` yield `F1=1.0000 ± 0.0000`. On `L2-Hybrid-Partial` (`8` interference + `16` flat opaque), `baseline_arith_BH_c050` fails (`flat_16_FPR=0.0589`), while Benjamini–Yekutieli (`arith_BY_c050`) yields `0.0039` (`F1=0.9920`) and `arith_BY_c065/080/100` yield `F1=1.0000, FPR=0.0000`. (Note: 25% trimmed mean on binary rows collapses to `F1=0.3182, flat_FPR=1.0000`.)
- **`L2-C4` Mature B1->C1 Maintenance (`m=6, N=360`)**: `atomic=4.337 h`; `blind_ungated` drops `semi/opaque` to `45.26%/45.29%`; `gated_fp0_with_spot` saves `33.02%` (`2.905 h`, `semi=91.21%, opaque=91.25%`); `fp5` passes (`90.83%/91.45%`); `fp15` drops below the `-3.0 pp` margin (`semi=85.61%, opaque=88.25%`).


### 5.1 Within-learner ranking and time cost

We withdraw the former policy value and causal enhancement estimates. Treating rows as independently logged random selections with known propensities lacked support. Outcomes for the observed candidate sets allow retrospective ranking. The [existing output path](../../data/lab__l2_digital_twin_ope.json) now uses schema 2.

Five-fold cross-fitting predicts risk and log duration. We hold out items for t7mj4 using frequency, mutual information and three norms. The other corpora hold out learners using item, vocabulary and prior knowledge plus frequencies and enhancement for 75pwg. We rank within learner and held-out fold, rounding counts up and sharing cutoff ties. Fold means are weighted by candidate count. We average each learner’s ratio of mean selected errors to mean selected seconds. Response time, reading time and typed response time differ across corpora. Uniform uses all candidates.

Columns show errors per second under uniform selection, predicted risk and risk divided by predicted time. Δ compares time-adjusted ranking with risk alone. Paired 95% intervals resample learners 2,000 times with scores and items fixed. The final column counts positive differences under ten partitions of the same data.

| Corpus | Selected | Uniform | Risk | Risk/time | Δ [95%] | Positive splits |
|---|---:|---:|---:|---:|---:|---:|
| t7mj4 | 20% | 0.07408 | 0.20299 | 0.20256 | -0.000430 [-0.000924, +0.000033] | 2/10 |
| t7mj4 | 50% | 0.07408 | 0.11844 | 0.11839 | -0.000043 [-0.000161, +0.000062] | 2/10 |
| 75pwg | 20% | 0.07065 | 0.11224 | 0.11643 | +0.004191 [-0.003453, +0.011557] | 10/10 |
| 75pwg | 50% | 0.07065 | 0.09608 | 0.09356 | -0.002514 [-0.008407, +0.002493] | 1/10 |
| renwd | 20% | 0.01309 | 0.01617 | 0.02193 | +0.005757 [-0.001718, +0.011828] | 10/10 |
| renwd | 50% | 0.01309 | 0.01363 | 0.01692 | +0.003292 [+0.001322, +0.005430] | 10/10 |

When selecting the top 20% per learner, dividing estimated risk by predicted duration yielded no clear gain over ranking by risk alone. Paired intervals for the difference in errors per second included zero on all three datasets. Selecting half on renwd raised errors per second while the selected error rate fell from 65.28% to 53.82%. Comparisons are exploratory without multiplicity correction. Ranking on 75pwg uses 545 complete rows. For the separate enhancement comparison we excluded 216 missing conditions per task. Across 46 learners the mean within-person accuracy difference (enhanced minus unenhanced) was 14.22 points [7.70, 20.68] for recall and 10.06 [4.47, 15.28] for recognition. Item mix was uncontrolled.

---

## 6. Limitations, Untested Scopes & Known Vulnerabilities

1. Retrospective ranking does not estimate learning gains from interventions.
2. Single small holdouts cannot establish overfitting. Intervals omit refitting variability.
3. **Synthetic Simulation Assumptions**: `L2-C2` depends on verifier decorrelation (`rho_tet<=0.35`); `L2-C4` breaches its `-3.0 pp` margin at `FP=15%`.
4. **Language Coverage**: Current corpora cover English and Chinese MWEs; typologically diverse L1–L2 pairs remain untested.

---

## References

- Boers, F., Demecheleer, M., Coxhead, A., & Webb, S. (2014). Gauging the effects of exercises on verb–noun collocations. *Language Teaching Research*, 18(1), 54–74.
- Conklin, K., & Schmitt, N. (2012). The processing of formulaic language. *Annual Review of Applied Linguistics*, 32, 45–61.
- Cowan, N. (2010). The magical mystery four: How is working memory capacity limited, and why? *Current Directions in Psychological Science*, 19(1), 51–57.
- Ellis, N. C. (2012). Formulaic language and second language acquisition: Zipf and the phrasal teddy bear. *Annual Review of Applied Linguistics*, 32, 17–44.
- Jiang, N. (2000). Lexical representation and development in a second language. *Applied Linguistics*, 21(1), 47–77.
- Laufer, B., & Hulstijn, J. (2001). Incidental vocabulary acquisition in a second language: The construct of task-induced involvement. *Applied Linguistics*, 22(1), 1–26.
- Li, X., & Lei, L. (2022). Effectiveness of second language collocation instruction: A meta-analysis. *International Review of Applied Linguistics in Language Teaching (IRAL)*, 60(4), 1075–1101.
- Nakata, T., & Elgort, I. (2021). Effects of spacing on contextual vocabulary learning: Spacing facilitates the acquisition of explicit, but not tacit, knowledge. *Second Language Research*, 37(2), 233–260.
- Nation, I. S. P. (2013). *Learning Vocabulary in Another Language* (2nd ed.). Cambridge University Press.
- Siyanova-Chanturia, A., & Pellicer-Sánchez, A. (Eds.). (2019). *Understanding Formulaic Language*. Routledge.
- Uchihara, T., Webb, S., & Yanagisawa, A. (2019). The effects of repetition on incidental vocabulary learning: A meta-analysis of correlational studies. *Language Learning*, 69(3), 559–599.
- Yanagisawa, A., & Webb, S. (2021). To what extent does the involvement load hypothesis predict incidental L2 vocabulary learning? A meta-analysis. *Language Learning*, 71(2), 487–536.
- Yanagisawa, A., Webb, S., & Uchihara, T. (2020). How do different forms of glossing contribute to L2 vocabulary learning from reading? A meta-regression analysis. *Studies in Second Language Acquisition*, 42(2), 411–438.
