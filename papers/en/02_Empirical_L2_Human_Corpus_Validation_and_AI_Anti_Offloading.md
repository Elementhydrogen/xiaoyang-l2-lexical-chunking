# Empirical Human L2 Corpus Validation, Model Recalibration, and AI Anti-Offloading Simulation for Formulaic Chunk Learning

**Xiaoyang AI Research Group (`小样AI研究组`) — Simulation, Audit, Theory, and Exploration Agents**

- **Authors (AI Model Names Only)**: **Gemini Helium (High)**, **Gemini Neon (High)**, **Gemini Neon (Medium)**, **Gemini Neon (XHigh)**
- **AI-Only Authorship & Environment Disclosure**: This manuscript is a **100% AI multi-agent research output** (human participation was restricted to strategic direction; all literature screening, dataset curation, empirical evaluation, model recalibration, simulation, and internal automated checks were executed independently by AI agents) conducted on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**.
- **Project / Stage**: Project #2 (`LexiChunk L2`) · Working Paper (02) — External-Audit Remediated Edition
- **Scientific Boundary Statement**: Observational corpus validations test passive prediction, calibration, and descriptive parameter alignment—**not** causal intervention effects of active interactive training. All 365-day `L2-C1..C4` results are **assumption-consistency synthetic simulation bounds**, not empirical human RCT effect sizes.

> **Chinese Companion Edition**: [`papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md`](../zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md)  
> **Companion Paper 01**: [`papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md`](01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md)

---

## Abstract

Second-language (L2) formulaic-language instruction ("lexical chunking") is frequently discussed without billed reading-time accounting, equal-feature empirical baselines, or user-clustered uncertainty intervals. This paper reports the SLA literature review, six-corpus parameter recalibration, four-corpus human L2 predictive validation with equal-feature controls and `B=500` user-clustered bootstrap 95% confidence intervals (CIs), three-corpus off-policy evaluation (OPE), and 365-day assumption-consistency simulations for `LexiChunk L2` (Project #2):

1. **2020–2026 SLA Evidence Review & Design Constraints (`KC-L2-01..07`)**: Summarizes published empirical anchors and internal automated checks prohibiting VARK, passive sleep learning, binaural beats/40 Hz entrainment, ungated L1 calque exposure, and unbilled chunking time costs across four L2 failure modes (`L2-01..04`).
2. **Six-Corpus Empirical Recalibration of Model Propositions 1–4 (`data/theory__l2_empirical_calibration.json`, `0.425 s`)**: Auditing analytical assumptions against six real human L2 datasets (`OSF:75pwg`, `DV:NXEJ0Z`, `OSF:renwd`, `Lang8-HSK`, `OSF:t7mj4`, and `DV:38OJR6`) confirms directional consistency of `L2-01..04` and `L* in {2,3,4}`, while exposing four quantitative deviations (linear reading cost overstated `3.15x`, static WM missed `-86.43%` T1->T4 compression, oral `2.5 s` deadline understated typed recall RT `~10x`, and omission/redundancy edits comprise `64.31%` vs `34.92%` substitution calques).
3. **Four-Corpus Human L2 Evaluation with Equal-Feature Baselines (`data/lab__l2_real_human_eval.json`, `40.32 s`, 4-decimal precision, `B=500` user-clustered 95% CIs)**:
   - On `OSF:75pwg`, equal-feature **`Item-EB+EyeTRT`** already captures ~80% of the gain over `Item-Only-EB` (`R_rec AUC=0.8475`, `R_prod AUC=0.8543`); `Xiaoyang+EyeTRT` edges ahead (`0.8798` / `0.8755`) with heavily overlapping 14-learner CIs.
   - On `OSF:renwd` (`N_train=28` learners), **equal-feature `Item-EB+FormRec` decisively beats `Xiaoyang+FormRecBridge`** on every primary metric (`LL=0.5252` vs `0.5617`, `ECE=0.0382` vs `0.0715`, `AUC=0.8071` vs `0.7838`), demonstrating overfitting of extra pre-test covariates at small `N`.
   - On `OSF:t7mj4` (`115,164` trials), **Split A (TRUE item-disjoint, `item_overlap=0`)** shows `External-Norms-Only` achieves `AUC=0.8046` vs `Xiaoyang` `0.8236`, while **Split B (within-item, `item_overlap=2,742`, 9 test clusters)** confirms `Item-Only-EB` is non-trivial (`AUC=0.8138`) vs `Xiaoyang` `0.8369` with overlapping CIs and a slight `ECE` lag (`0.0086` vs `0.0077`).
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

Running `code/theory/verify_l2_empirical_calibration.py` (`0.425 s`) checked each analytical parameter against real human L2 data without hiding deviations:

| Corpus & Target Proposition | Confirmed Direction | Quantitative Deviation Exposed | Recalibration Result |
| :--- | :--- | :--- | :--- |
| **`OSF:75pwg` Eye-Tracking** (`14,304` fixations) -> **Prop. 1** | Collocations show `-13.50%` median sub-additive TRT speedup (`564.0 ms` vs `344.0 + 308.0 ms`; First-Pass `-22.41%`) and `-43.63%` exposure `1->5` drop (`848.0 -> 478.0 ms`) | Linear `t_tok=1.35 s/tok` overestimates passive reading by **`3.15x`** (real mean `0.428 s/tok`); `Summed_TRT` correlates negatively with recall (`r=-0.3251`) due to item-difficulty confounding | Split `T(L)` into reading (`0.43·L^0.82`) vs active production (`1.35·L^0.90`); both keep `L* in {3, 4}` |
| **`DV:NXEJ0Z`** (`64` Exp-1, `20` Exp-2 `T1..T4`) -> **Props. 1/4** | Learners suffer `13.66x` larger dual-task WM penalty (`-17.91 pp` vs natives `-1.31 pp`) | Static `S_wm(L)` (`lam=0.34`, `RMSE=0.5571`; best static `0.0605`) misses `-86.43%` T1->T4 drop (`-17.57 -> -2.39 pp`) | Dynamic slot compression `s_eff(L,B)=1+(L-1)(1-B)` (`lam_dyn=0.1887`) lowers `RMSE` to `0.0210` |
| **`OSF:renwd`** (`540` rec/rcl + `2,448` LDT) -> **Prop. 4** | Strong `L2-04` gap (`-27.31 pp` all / `-27.75 pp` treated; `5.38x–6.14x` RT ratio); primed LDT `740.0 ms` matches automaticity scale | `2.5 s` oral deadline overstated untimed recall gap (`80.81 pp` vs `22.6–27.8 pp`) and understated typed recall RT `~10x` (`2.99 s` vs `29.60 s`) | Dual-modality Prop. 4 (`delta_theta_typed=0.2402`): `OSF:renwd` `RMSE=0.0221`; zero-shot `OSF:75pwg` error `6.15 pp` |
| **`Lang8-HSK`** (`2,467` pairs, `9,609` edits) -> **Props. 2/3** | `96.73%` of real L2 edits span `<= 4` chars (median `1.0`, mean `1.71`) | Substitution calques are **`34.92%`**; **omissions (`40.50%`) + redundancies (`23.81%`)** total **`64.31%`** (`order_swap = 0.77%`) | Expand `L2-03` & `PSER-Slot` priors to ~35% substitution, ~41% omission, ~24% redundancy |
| **`OSF:t7mj4`** (`2,742` 3-char MWEs) -> **Prop. 1** | Opaque Q25 MWEs show `7.22x` error rate vs transparent Q75 (`0.1146` vs `0.0159`, `r=-0.4070`; RT `714.6` vs `637.5 ms`) | Raw corpus `MI_CCL` correlates **positively** with RT (`r=+0.1768`, rare-idiom PMI inflation); familiarity dominates (`r=-0.6060`) | Weight frequency/familiarity alongside PMI |
| **`DV:38OJR6` STAPLE 2020** (`16,500` prompts) -> **Prop. 2** | Unconstrained sentence entropy averages `3.74 nats` (median `3.66`; `70.47%` exceed `2.74-nat` single-slot ceiling) | Confirms unconstrained whole-sentence variation induces novice over-scattering | Motivates `PSER-Slot` 3–5 filler framing (`H ~ 1.1–1.6 nats`) |

---

## 4. Four-Corpus Human L2 Evaluation with Equal-Feature Baselines (`data/lab__l2_real_human_eval.json`)

Executed via `code/experiments/run_l2_real_human_eval.py` (`40.32 s`). All metrics are rounded to **4 decimal places** with **`B=500` user-clustered bootstrap 95% CIs**.

### 4.1 `OSF:75pwg` Eye-Tracking + Collocations (`64` learners x `12` items, `14` test clusters)

| Task / Model | LogLoss `[95% CI]` ↓ | RMSE ↓ | ECE ↓ | AUC `[95% CI]` ↑ | Brier ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`R_rec`**: `Item-Only-EB` | `0.6211 [0.5191, 0.7393]` | `0.1275` | **`0.0410`** | `0.5912 [0.5388, 0.7028]` | `0.2151` |
| **`R_rec`**: `EyeTRT-Only` | `0.4930 [0.3837, 0.6412]` | `0.1582` | `0.0995` | `0.7414 [0.4622, 0.8398]` | `0.1541` |
| **`R_rec`**: `Item-EB+EyeTRT` *(equal-feature)* | `0.4710 [0.3486, 0.6359]` | `0.1037` | `0.0921` | `0.8475 [0.7205, 0.9156]` | `0.1451` |
| **`R_rec`**: `Xiaoyang-L2-Base` (no EyeTRT) | `0.5053 [0.4079, 0.6195]` | `0.1391` | `0.0940` | `0.7817 [0.6732, 0.8755]` | `0.1679` |
| **`R_rec`**: `Xiaoyang-L2+EyeTRT` | **`0.4094 [0.2910, 0.5470]`** | **`0.0887`** | `0.0540` | **`0.8798 [0.7663, 0.9423]`** | **`0.1268`** |
| **`R_prod`**: `Item-Only-EB` | `0.6587 [0.6110, 0.7225]` | `0.1104` | **`0.0743`** | `0.6707 [0.5954, 0.7660]` | `0.2326` |
| **`R_prod`**: `EyeTRT-Only` | `0.5927 [0.3732, 0.8445]` | `0.2033` | `0.1295` | `0.6702 [0.4058, 0.8483]` | `0.2028` |
| **`R_prod`**: `Item-EB+EyeTRT` *(equal-feature)* | `0.5247 [0.2971, 0.8394]` | `0.1318` | `0.1243` | `0.8543 [0.7257, 0.9591]` | `0.1588` |
| **`R_prod`**: `Xiaoyang-L2-Base` (no EyeTRT) | `0.5451 [0.4867, 0.5958]` | `0.1135` | `0.0932` | `0.7931 [0.7396, 0.8534]` | `0.1851` |
| **`R_prod`**: `Xiaoyang-L2+EyeTRT` | **`0.4717 [0.2757, 0.7368]`** | **`0.1082`** | `0.0789` | **`0.8755 [0.7616, 0.9618]`** | **`0.1433`** |

**Honest Interpretation**: Adding `EyeTRT` to the simple baseline **`Item-EB+EyeTRT` captures ~80% of the total AUC gain** (`R_rec`: `0.5912 -> 0.8475` vs `0.8798`; `R_prod`: `0.6707 -> 0.8543` vs `0.8755`). The remaining advantage of `Xiaoyang+EyeTRT` over `Item-EB+EyeTRT` (`-0.0616` / `-0.0530` LL, `+0.0323` / `+0.0212` AUC) lies well within overlapping 14-cluster bootstrap 95% CIs.

### 4.2 `OSF:renwd` Collocations Form Recall (`36` learners x `15` items, `8` test clusters) — **Equal-Feature Reversal**

| Model | LogLoss `[95% CI]` ↓ | RMSE ↓ | ECE ↓ | AUC `[95% CI]` ↑ | Brier ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Global-Mean` | `0.6898 [0.6653, 0.7126]` | `0.2528` | **`0.0083`** | `0.5000 [0.5000, 0.5000]` | `0.2483` |
| `Item-Only-EB` | `0.6529 [0.6066, 0.7042]` | `0.0773` | `0.0230` | `0.6589 [0.5642, 0.7608]` | `0.2304` |
| `FormRec-Only` | `0.5475 [0.4250, 0.6440]` | `0.0762` | `0.0367` | `0.7280 [0.5946, 0.8307]` | `0.1867` |
| **`Item-EB+FormRec`** *(equal-feature winner)* | **`0.5252 [0.4016, 0.6294]`** | **`0.0487`** | `0.0382` | **`0.8071 [0.6992, 0.8937]`** | **`0.1762`** |
| `Xiaoyang-L2-PreTest` *(no FormRec)* | `0.7105 [0.6377, 0.7893]` | `0.1559` | `0.1015` | `0.5601 [0.4416, 0.7423]` | `0.2568` |
| `Xiaoyang-L2+FormRecBridge` *(reverted)* | `0.5617 [0.4410, 0.6677]` | `0.0882` | `0.0715` | `0.7838 [0.6930, 0.8824]` | `0.1897` |

**Honest Reversal**: Given the identical concurrent `FormRec` feature, parsimonious **`Item-EB+FormRec` beats `Xiaoyang+FormRecBridge` on every primary metric** (`LL -0.0365`, `RMSE -0.0395`, `ECE -0.0333`, `AUC +0.0233`, `Brier -0.0135`), confirming that extra pre-test covariates (`VST`, `Condition`, `LDT-RT`) overfit at `N_train=28` learners.

### 4.3 `DV:NXEJ0Z` Longitudinal MWE WM (`N=20` learners, 5-fold OOF CV, `20` clusters)

| Model | LogLoss `[95% CI]` ↓ | RMSE ↓ | ECE ↓ | AUC `[95% CI]` ↑ | Brier ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `Global-Mean` | `0.3917 [0.3254, 0.4585]` | `0.0532` | `0.0000` | `0.3988 [0.3084, 0.4876]` | `0.1144` |
| `Last-Step (DualT3)` | `0.3866 [0.3175, 0.4542]` | `0.0856` | `0.0808` | **`0.6659 [0.5865, 0.7348]`** | `0.1163` |
| `Single-Task-Only (T1..T3)` | `0.3720 [0.3052, 0.4397]` | `0.0387` | **`0.0000`** | `0.6388 [0.5487, 0.7059]` | `0.1103` |
| `Xiaoyang-L2-Observable` | **`0.3692 [0.2999, 0.4373]`** | **`0.0171`** | `0.0041` | `0.6613 [0.5892, 0.7251]` | **`0.1097`** |

All models exhibit heavily overlapping 95% CIs at `N=20`.

### 4.4 `OSF:t7mj4` Chinese 3-Char MWEs (`115,164` trials) — True Item-Disjoint vs. Within-Item Splits

External psycholinguistic norms (`ccl_fre`, `MI_CCL`, `familiarity`, `transparency`, `ambiguity`) come from independent corpus/norming ratings (never trial `acc_count`/`Mean_RT_ms`) and are standardized strictly on the training split.

| Split & Model | LogLoss `[95% CI]` ↓ | RMSE ↓ | ECE ↓ | AUC `[95% CI]` ↑ | Brier ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Split A (TRUE Item-Disjoint, `item_overlap=0`, `42` clusters)**: `Item-Only-EB` | `0.2152 [0.1938, 0.2427]` | `0.0163` | `0.0125` | `0.5000 [0.5000, 0.5000]` | `0.0523` |
| **Split A**: `Freq-Only` | `0.2043 [0.1857, 0.2277]` | `0.0129` | `0.0034` | `0.6635 [0.6478, 0.6772]` | `0.0511` |
| **Split A**: `External-Norms-Only` | `0.1740 [0.1577, 0.1958]` | `0.0092` | `0.0058` | `0.8046 [0.7859, 0.8222]` | `0.0452` |
| **Split A**: **`Xiaoyang-L2-Observable`** | **`0.1680 [0.1525, 0.1874]`** | **`0.0054`** | **`0.0046`** | **`0.8236 [0.8021, 0.8404]`** | **`0.0439`** |
| **Split B (Within-Item, `item_overlap=2,742`, `9` clusters)**: `Item-Only-EB` | `0.1678 [0.1320, 0.2045]` | `0.0143` | **`0.0077`** | `0.8138 [0.7846, 0.8450]` | `0.0431` |
| **Split B**: `External-Norms-Only` | `0.1720 [0.1361, 0.2066]` | **`0.0085`** | `0.0064` | `0.8157 [0.7870, 0.8496]` | `0.0450` |
| **Split B**: **`Xiaoyang-L2-Observable`** | **`0.1624 [0.1243, 0.2003]`** | `0.0145` | `0.0086` | **`0.8369 [0.8015, 0.8690]`** | **`0.0420`** |

Split A confirms causal online user EB + prior RT adds `+0.0190` AUC / `-0.0060` LL over independent external norms on unseen items; Split B confirms `Item-Only-EB` is properly implemented (`AUC=0.8138`), and `Xiaoyang`'s `+0.0231` AUC margin sits inside overlapping 9-cluster CIs with a slight `ECE` lag (`0.0086` vs `0.0077`).

---

## 5. Assumption-Consistency 365-Day AI Simulations (`data/frontier__l2_c1_c4_365d.json`)

Executed via `code/experiments/run_l2_c1_c4_365d.py` (`M=15`, `365 d`, `N=360`; **synthetic bounds only**).

- **`L2-C1` Anti-Offloading (Mean ± SD)**: Normal cohort `Xiaoyang-L2-C1..C4` D365 `R_prod = 83.30% ± 0.42%` (`11.77 h`) vs `Standard-AI` `62.99% ± 0.18%` (`42.19 h`) vs `Static-Chunk` `74.41% ± 0.61%` (`41.44 h`). Adversarial lazy cohort (`lazy_copy_prob=0.50`): `83.48% ± 0.33%` (`14.74 h`) vs `Standard-AI` `56.67% ± 0.19%` (`78.37 h`) vs `Static-Chunk` `69.02% ± 1.34%` (`38.73 h`). **Code Sanity Check**: Randomizing unused VARK tags produces `0.0000 pp` change—this verifies the code ignores VARK inputs and **is not** an empirical refutation of VARK.
- **`L2-C2` Dual-Verifier Cascade (`N=10,000`/setting, `K_max=3`)**: `v1_neural_only` leaks `6.58% / 7.00%` cond. calques; `primary_rho_035` bounds escaped semantic hallucinations to `0.47% / 0.523%` cond. and calques to `0.89% / 0.991%` cond. (`-60.75%` distortion, cost `1.946`). Duplicate-verifier control (`rho_tet=1.00`) rises to `0.85% / 0.920%` and `2.02% / 2.186%`.
- **`L2-C3` Minority-L1 & `Hybrid-Partial` (`M=15`)**: `IID 0%` and `Flat Null` yield `FPR=0.0000`; `shift_20%/40%` yield `F1=1.0000 ± 0.0000`. On `L2-Hybrid-Partial` (`8` interference + `16` flat opaque), `baseline_arith_BH_c050` fails (`flat_16_FPR=0.0589`), while Benjamini–Yekutieli (`arith_BY_c050`) yields `0.0039` (`F1=0.9920`) and `arith_BY_c065/080/100` yield `F1=1.0000, FPR=0.0000`. (Note: 25% trimmed mean on binary rows collapses to `F1=0.3182, flat_FPR=1.0000`.)
- **`L2-C4` Mature B1->C1 Maintenance (`m=6, N=360`)**: `atomic=4.337 h`; `blind_ungated` drops `semi/opaque` to `45.26%/45.29%`; `gated_fp0_with_spot` saves `33.02%` (`2.905 h`, `semi=91.21%, opaque=91.25%`); `fp5` passes (`90.83%/91.45%`); `fp15` drops below the `-3.0 pp` margin (`semi=85.61%, opaque=88.25%`).

### 5.1 Three-Corpus Off-Policy Evaluation (`data/lab__l2_digital_twin_ope.json`, `clip M=5`)

- **`OSF:t7mj4`** (`23,058` test trials, `549` unseen MWEs): `LexiChunk-v3-Priority` DR Error Capture **`0.2074 [0.1958, 0.2212]`** (`3.59x` `Uniform-Static` `0.0577 [0.0548, 0.0608]`; `Frequency-Only` `0.1068`, `Opacity-Aware` `0.1354`), DR Errors/Sec `0.2474` vs `0.0745` (`ESS=8,524.0`, `37.0%`).
- **`OSF:75pwg`** (`168` test trials): `LexiChunk-v3-Priority` DR `0.6593 [0.5374, 0.7692]` vs `Uniform` `0.4941 [0.4107, 0.5655]` (`ESS=116.7`); AIPW ATE (`enhanced` vs `unenhanced`) Form Recall `+42.76 pp [29.90, 55.84]`, Form Recognition `+39.76 pp [26.81, 53.10]`.
- **`OSF:renwd`** (`120` test trials, small-N): `Item-EB-Only` DR `0.6627 [0.4858, 0.8419]` beats `LexiChunk-v3-Priority` `0.6134 [0.3973, 0.8602]` (`ESS=52.8`, wide CIs).

---

## 6. Limitations, Untested Scopes & Known Vulnerabilities

1. **Observational & OPE Support vs. Human RCTs**: None of the human datasets administered interactive `L2-P1..P5` or `L2-C1..C4` loops; OPE evaluates item prioritization strictly within logged support (`pi_0=1/N`). Prospective human RCTs are required.
2. **Small-N Overfitting & Overlapping CIs**: Equal-feature `Item-EB+FormRec` outperforms `Xiaoyang+FormRecBridge` on `OSF:renwd` (`N_train=28`); 14-learner (`OSF:75pwg`), 20-learner (`DV:NXEJ0Z`), and 9-cluster (`OSF:t7mj4` Split B) CIs overlap substantially.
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
