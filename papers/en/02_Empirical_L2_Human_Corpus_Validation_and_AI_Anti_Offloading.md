# Empirical Human L2 Corpus Validation, Theoretical Recalibration, and AI Anti-Offloading Co-Adaptation for Formulaic Chunk Learning

**Xiaoyang AI Research Group (`小样AI研究组`) — Red-Team Audit Group / Experimental Validation Group / Theory Group / Frontier Exploration Group**

- **Authors (AI Model Names Only)**: **Gemini Helium (High)**, **Gemini Neon (High)**, **Gemini Neon (Medium)**, **Gemini Neon (XHigh)**
- **AI-Only Authorship & Environment Disclosure**: This manuscript is a **100% AI multi-agent research output** (human participation was restricted to strategic direction; all literature auditing, dataset curation, empirical evaluation, mathematical recalibration, simulation, and red-team review were executed independently by AI agents) conducted on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**.
- **Project / Stage**: Project #2 (`LexiChunk L2`) · Sprint-1 → Sprint-2 Working Paper (02)
- **Scientific Boundary Statement**: Observational corpus validations test passive prediction, calibration, and empirical parameter alignment—**not** causal intervention effects of active interactive training. All 365-day `L2-C1..C4` results are synthetic simulation bounds rather than empirical human RCT effect sizes.

> **Chinese Companion Edition**: [`papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md`](../zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md)  
> **Companion Paper 01**: [`papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md`](01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md)

---

## Abstract

Second-language (L2) formulaic-language instruction ("lexical chunking") is frequently promoted using unbilled reading-time assumptions, isolated simulation toys, or AI translation workflows that induce cognitive offloading and unidiomatic L1 calques. This paper reports the red-team auditing, empirical theory recalibration, multi-corpus human L2 predictive validation, and 365-day AI anti-offloading evaluation conducted for `LexiChunk L2` (Project #2):

1. **2020–2026 Red-Team SLA Charter (`XY-L2-AUDIT-2026-001`)**: Classifies formulaic-language mechanisms into `[GREEN]` / `[YELLOW]` / `[RED]` evidence tiers, bans VARK, passive sleep learning, binaural beats/40 Hz entrainment, ungated L1 calque exposure, and unbilled "free-lunch" chunking, and enforces seven kill criteria (`KC-L2-01..07`) across four physical traps (`L2-01..04`).
2. **Six-Corpus Empirical Recalibration of Theorems 1–4 (`data/theory__l2_empirical_calibration.json`, `0.425 s`, `ALL_PASS`)**: Auditing analytical assumptions against six real human L2 datasets (`OSF:75pwg` eye-tracking, `DV:NXEJ0Z` working-memory & `T1..T4` longitudinal compression, `OSF:renwd` recognition/recall/LDT RT, `Lang8-HSK` `9,609` atomic edits, `OSF:t7mj4` `2,742` Chinese 3-char MWEs, and `DV:38OJR6` Duolingo STAPLE 2020 `16,500` prompts) confirms optimal local chunk lengths `L* in {2,3,4}` and directionality of `L2-01..04`, while exposing and recalibrating four quantitative deviations (linear reading time tax overstated `3.15x`, static WM penalty missed `-86.43%` T1→T4 compression, oral `2.5 s` deadline understated typed recall RT `~10x`, and substitution calques represent `34.92%` of edits vs `64.31%` omission/redundancy).
3. **Four-Corpus Real Human L2 Predictive Evaluation (`data/lab__l2_real_human_eval.json`, `3.71 s`)**: Under strict zero-leakage splits, `Xiaoyang-L2-Observable` sweeps all 6/6 metrics on cold-start `OSF:t7mj4` (`115,164` trials, `AUC=0.831346`, `ECE=0.002437`), gains `+0.09815` AUC on `OSF:75pwg` when adding eye-tracking `Summed_TRT` (`AUC=0.879807`), and improves `DV:NXEJ0Z` longitudinal `LL`/`RMSE`/`Brier`/`MAE`, while honestly **losing** to `Item-Only-EB` on `OSF:renwd` pre-test-only form recall (`LL=0.710540` vs `0.652876`) until receptive `FormRec` is bridged (`AUC=0.783776`).
4. **AI Era Anti-Offloading & Dual-Verifier Cascade (`data/frontier__l2_c1_c4_365d.json`, `M=15 x 365 d`)**: `L2-C1` lifts Day-365 unassisted `R_prod` vs `Standard-AI-Translator` by **`+20.32 pp`** (normal) and **`+26.81 pp`** (adversarial lazy, `VARK-null = +0.0000 pp`). `L2-C2` (`rho_tet=0.35, K_max=3`) suppresses escaped semantic hallucinations to **`0.470% / 0.523%` cond.** and grammatical L1 calques to **`0.890% / 0.991%` cond.** (`-60.75%` distortion). `L2-C3` resolves Project #1's `C3-Hybrid-Partial` false-positive defect via Benjamini–Yekutieli (`BY`) FDR (`flat_16_FPR: 0.0589 -> 0.0039` at `c=0.50`, `0.0000` at `c>=0.65`). `L2-C4` saves **`33.02%`** annual maintenance hours at `FP=0%` and holds at `FP=5%`, while crossing the `-3.0 pp` margin at `FP=15%` (`semi=-5.69 pp`, `opaque=-3.02 pp`).

---

## 1. Red-Team SLA Evidence Audit & Mandatory Charter (`XY-L2-AUDIT-2026-001`)

Full audit specifications reside in `docs/audit/l2_red_team_lit_and_charter.md`. Key binding decisions:

- **`[GREEN]` Strong Empirical Evidence**: Explicit MWE/collocation instruction (Li & Lei, 2022, *IRAL*, **`d = 1.415`**, 95% CI `[1.189, 1.641]`, `N=3,859`); spaced & effortful retrieval (Nakata & Elgort, 2021; Uchihara, Webb & Yanagisawa, 2019, `r = 0.34`, `N=1,918`); Involvement Load Hypothesis (Yanagisawa & Webb, 2021, *Lang. Learn.*, `15.0%` immediate / `5.1%` delayed variance, **`Evaluation > Need > Search`**); errorless holistic first encounter (Boers et al., 2014); multi-tier L1–L2 congruency (Wolter et al., 2025); and Cowan's ~4-slot working-memory limit (Cowan, 2010).
- **`[YELLOW]` Conditionally Guarded**: Incidental-only exposure, tacit spacing gains, hypercorrection risk from explicit calque warnings (`ASP-Calque` must include **`>= 25–30%`** valid congruent collocations), figurative glosses (100% billed), and response time (pre-trial `Prior-RT` permitted; concurrent `RT` restricted to post-trial feedback).
- **`[RED]` Zero-Tolerance Bans**: `VARK` (`d = 0.04`), passive sleep learning / blind sleep TMR, binaural beats / 40 Hz gamma entrainment, **ungated L1 verbatim calque exposure (`ASP-Calque-Ungated`)**, **unbilled "free-lunch" chunking**, and inherited `W4b` hyperbolic viewports.
- **Four Physical Traps & Seven Kill Criteria (`KC-L2-01..07`)**: `L2-01` (4-slot WM overload, `Overlong-Chunk-7tok`), `L2-02` (frozen-slot rigidity, `Xfer`), `L2-03` (L1 negative transfer/calque, `Calque_Err`), and `L2-04` (receptive–productive asymmetry, `R_rec` vs timed `R_prod`). `KC-L2-01..07` mandate 100% billed time taxes, `<=4` novel slots, D90 `Xfer` superiority, `ASP-Calque` maturity gating + truth seal, separate `R_rec`/`R_prod` reporting, `PublicObservation` zero-oracle isolation, and honest disclosure of overall + conditional hallucination escape rates.

---

## 2. Multi-Source Public L2 Dataset Catalog (`data/l2_public_data_catalog.json` v2.0)

`data-scout` surveyed 7 platforms (GitHub, OSF, Harvard Dataverse, HuggingFace, Zenodo/Figshare, SLA archives), cataloged 14 entries, and staged 22 parsed CSV/TSV files under `/tmp/xiaoyang_l2_datasets/parsed/` (zero `>5 MB` raw CSVs committed to git). Notable real human benchmarks include `OSF:75pwg` (`14,304` eye-tracking fixations + `768` rec / `768` recall), `OSF:renwd` (`540` rec/recall/meaning + `2,448` primed LDT), `DV:NXEJ0Z` (Exp-1 `64` learners/natives + `32` WM spans + Exp-2 `20` longitudinal `T1..T4`), `hf_lang8_hsk_valid.tsv` (`2,467` error→correction pairs, `9,609` atomic edits), `OSF:t7mj4` (`115,164` trials, `2,742` Chinese 3-char MWEs), and `DV:38OJR6` Duolingo STAPLE 2020 (`16,500` prompts across 5 L2 tracks).

---

## 3. Six-Corpus Empirical Calibration of Theorems 1–4 (`data/theory__l2_empirical_calibration.json`)

Running `code/theory/verify_l2_empirical_calibration.py` (`0.425 s`, `status: ALL_PASS`) audited every Sprint-1 analytical parameter against human data without cherry-picking deviations:

| Corpus & Target Theorem | Confirmed Direction | Quantitative Deviation Exposed | Recalibration Result |
| :--- | :--- | :--- | :--- |
| **`OSF:75pwg` Eye-Tracking** (`14,304` fixations) → **Theorem 1** | Collocations show **`-13.50%`** median sub-additive TRT speedup (`564.0 ms` vs `344.0 + 308.0 ms`; First-Pass **`-22.41%`**) and **`-43.63%`** exposure `1→5` drop (`848.0 → 478.0 ms`) | Sprint-1 linear `t_tok=1.35 s/tok` overestimates passive reading by **`3.15x`** (real mean `0.428 s/tok`); `Summed_TRT` correlates negatively with recall (`r=-0.3251`) due to item-difficulty confounding | Split `T(L)` into reading (`0.43·L^0.82`) vs active production (`1.35·L^0.90`); both preserve **`L* in {3, 4}`** |
| **`DV:NXEJ0Z`** (`64` Exp-1, `20` Exp-2 `T1..T4`) → **Theorems 1/4** | Learners suffer **`13.66x`** larger dual-task WM penalty (`-17.91 pp` vs natives `-1.31 pp`) | Static `S_wm(L)` (`lam=0.34`, `RMSE=0.5571`; best static `0.0605`) misses **`-86.43%`** T1→T4 longitudinal drop (`-17.57 → -2.39 pp`) | Dynamic slot compression `s_eff(L,B)=1+(L-1)(1-B)` (`lam_dyn=0.1887`) reduces `T1..T4` **`RMSE` to `0.0210`** (`2.88x` cut) |
| **`OSF:renwd`** (`540` rec/rcl + `2,448` LDT) → **Theorem 4** | Strong `L2-04` gap (`-27.31 pp` all / `-27.75 pp` treated; **`5.38x–6.14x`** RT ratio); primed LDT `740.0 ms` matches automaticity band | `2.5 s` oral deadline overstated untimed recall gap (`80.81 pp` vs `22.6–27.8 pp`) and understated self-paced typed recall RT **`~10x`** (`2.99 s` vs `29.60 s`) | Dual-modality Theorem 4 (`delta_theta_typed=0.2402`): `OSF:renwd` `RMSE=0.0221`; zero-shot transfer to `OSF:75pwg` error **`6.15 pp`** |
| **`Lang8-HSK`** (`2,467` pairs, `9,609` edits) → **Theorems 2/3** | **`96.73%`** of real L2 edits span `<= 4` chars (median `1.0`, mean `1.71`) | Substitution calques are only **`34.92%`** of edits; **omissions (`40.50%`) + redundancies (`23.81%`)** total **`64.31%`** (`order_swap = 0.77%`) | Expand `L2-03` & `PSER-Slot` priors to ~35% substitution, ~41% omission, ~24% redundancy |
| **`OSF:t7mj4`** (`2,742` 3-char MWEs) → **Theorem 1** | Opaque Q25 MWEs show **`7.22x`** error rate vs transparent Q75 (`0.1146` vs `0.0159`, `r=-0.4070`; RT `714.6` vs `637.5 ms`, `r=-0.3704`) | Raw corpus `MI_CCL` correlates **positively** with RT (`r=+0.1768`, rare-idiom PMI inflation), while familiarity dominates (`r=-0.6060`) | Weight frequency/familiarity alongside PMI rather than relying on raw PMI |
| **`DV:38OJR6` STAPLE 2020** (`16,500` prompts) → **Theorem 2** | Unconstrained sentence entropy averages **`3.74 nats`** (median `3.66`; **`70.47%`** exceed Theorem 2's `2.74-nat` single-slot ceiling) | Confirms unconstrained whole-sentence variation induces novice over-scattering | Justifies `PSER-Slot`'s bounded 3–5 filler framing (`H ~ 1.1–1.6 nats`) |

---

## 4. Four-Corpus Real Human L2 Predictive Validation (`data/lab__l2_real_human_eval.json`)

Executed via `code/experiments/run_l2_real_human_eval.py` (`3.71 s`) under strict zero-leakage learner/temporal splits.

### 4.1 `OSF:75pwg` Eye-Tracking + Collocations (`64` learners x `12` items, 80/20 learner holdout)

| Task / Model | LogLoss ↓ | RMSE(bins) ↓ | ECE ↓ | AUC ↑ | Brier ↓ | MAE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`R_rec`**: `Item-Only-EB` | `0.621122` | `0.127506` | **`0.040951`** | `0.591231` | `0.215054` | `0.434375` |
| **`R_rec`**: `Xiaoyang-L2-Base` | `0.505251` | `0.139087` | `0.093971` | `0.781657` | `0.167923` | `0.348256` |
| **`R_rec`**: **`Xiaoyang-L2+EyeTRT`** | **`0.409391`** | **`0.088656`** | `0.054038` | **`0.879807`** | **`0.126825`** | **`0.248773`** |
| **`R_prod`**: `Item-Only-EB` | `0.658728` | `0.110432` | **`0.074294`** | `0.670659` | `0.232620` | `0.446936` |
| **`R_prod`**: `Xiaoyang-L2-Base` | `0.545140` | `0.113498` | `0.093240` | `0.793125` | `0.185087` | `0.375733` |
| **`R_prod`**: **`Xiaoyang-L2+EyeTRT`** | **`0.471680`** | **`0.108232`** | `0.078903` | **`0.875549`** | **`0.143349`** | **`0.285168`** |

Adding pre-test eye-tracking `Summed_TRT` boosts `R_rec` by **`+0.09815` AUC / `-0.09586` LL** and `R_prod` by **`+0.08242` AUC / `-0.07346` LL**, with modest `ECE` losses vs `Item-Only-EB`.

### 4.2 `OSF:renwd` Collocations Form Recall (`36` learners x `15` items, `L2-04` gap `-27.04 pp`)

| Model | LogLoss ↓ | RMSE(bins) ↓ | ECE ↓ | AUC ↑ | Brier ↓ | MAE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Global-Mean` | `0.689811` | `0.252763` | **`0.008333`** | `0.500000` | `0.248333` | `0.497222` |
| `Item-Only-EB` | `0.652876` | **`0.077323`** | `0.023003` | `0.658881` | `0.230401` | `0.462540` |
| `Xiaoyang-L2-PreTest` *(honest loss)* | `0.710540` | `0.155933` | `0.101547` | `0.560140` | `0.256795` | `0.479257` |
| **`Xiaoyang-L2+FormRecBridge`** | **`0.561682`** | `0.088156` | `0.071469` | **`0.783776`** | **`0.189655`** | **`0.383658`** |

**Honest Negative Finding**: With only `28` training learners, pre-test-only features (`VST`, `PriorKnow`, `Condition`, `LDT-RT`) **lose** to `Item-Only-EB` (`+0.057664` LL, `-0.098741` AUC). Adding observable receptive `FormRec` bridges the receptive–productive gap (`-0.148858` LL, **`+0.223636` AUC** vs PreTest).

### 4.3 `DV:NXEJ0Z` Longitudinal MWE WM (`N=20`, 5-fold OOF CV predicting `DualT4` from `T1..T3`)

| Model | LogLoss ↓ | RMSE(bins) ↓ | ECE ↓ | AUC ↑ | Brier ↓ | MAE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Last-Step (DualT3)` | `0.386641` | `0.085645` | `0.080783` | **`0.665939`** | `0.116263` | `0.080783` |
| `Single-Task-Only (T1..T3)` | `0.372044` | `0.038716` | **`0.000036`** | `0.638798` | `0.110317` | `0.044885` |
| **`Xiaoyang-L2-Observable`** | **`0.369248`** | **`0.017136`** | `0.004102` | `0.661317` | **`0.109715`** | **`0.041192`** |

### 4.4 `OSF:t7mj4` Chinese 3-Char MWEs (`115,164` trials, causal 80/20 per participant, `0` leakage)

| Model | LogLoss ↓ | RMSE(bins) ↓ | ECE ↓ | AUC ↑ | Brier ↓ | MAE ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Global-Mean` | `0.220682` | `0.013265` | `0.003873` | `0.500000` | `0.054369` | `0.105281` |
| `Freq-Only` | `0.210620` | `0.016250` | `0.006257` | `0.671132` | `0.053058` | `0.102061` |
| `Item-Only-EB` | `0.223273` | `0.020146` | `0.015650` | `0.500000` | `0.054598` | `0.094863` |
| **`Xiaoyang-L2-Observable`** | **`0.172864`** | **`0.005936`** | **`0.002437`** | **`0.831346`** | **`0.045963`** | **`0.091673`** |

Combining transferable MWE norms (`ccl_fre`, `MI_CCL`, `familiarity`, `transparency`, `ambiguity`) with causal online user EB and `prior_user_rt` outperforms all baselines on **6/6** metrics. Note the learned negative coefficient on raw `MI_CCL` (`-0.22876`) vs positive `familiarity` (`+1.02829`) and `transparency` (`+0.26979`), corroborating Section 3's finding.

---

## 5. AI Era Anti-Offloading & Dual-Verifier 365-Day Simulation (`data/frontier__l2_c1_c4_365d.json`)

Executed via `code/experiments/run_l2_c1_c4_365d.py` (`M=15`, `365 d`, `N=360`: `216` transparent + `72` semi-opaque + `72` opaque; vacation gap `Day 180–193`; synthetic bounds only).

### 5.1 `L2-C1` Anti-Full-Sentence-Translation Offloading (`VARK-null = +0.0000 pp, p = 1.0000`)

| Cohort / Policy | D365 `R_rec` | D365 `R_prod` | D365 `Xfer` | D365 `Calque` | Hours/Yr | Offloads / Dropouts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Normal**: `Standard-AI-Translator` | `74.51%` | `62.99% ± 0.18%` | `39.30%` | `23.80%` | `42.19 h` | `1153.1` / `0.0` |
| **Normal**: `Isolated-Word-FSRS6` | `73.70%` | `63.32% ± 0.51%` | `41.53%` | `39.37%` | `59.38 h` | `0.0` / `7.3` |
| **Normal**: `Static-Chunk-FSRS6` | `82.87%` | `74.41% ± 0.61%` | `49.88%` | `14.41%` | `41.44 h` | `0.0` / `4.3` |
| **Normal**: **`Xiaoyang-L2-C1..C4`** | **`87.97%`** | **`83.30% ± 0.42%`** | **`57.28%`** | **`7.84%`** | **`11.77 h`** | `28.5` / `0.0` |
| **Lazy (`0.50`)**: `Standard-AI-Translator` | `69.29%` | `56.67% ± 0.19%` | `37.26%` | `33.63%` | `78.37 h` | `14870.1` / `0.0` |
| **Lazy (`0.50`)**: `Static-Chunk-FSRS6` | `76.85%` | `69.02% ± 1.34%` | `46.02%` | `20.43%` | `38.73 h` | `0.0` / `29.9` |
| **Lazy (`0.50`)**: **`Xiaoyang-L2-C1..C4`** | **`88.26%`** | **`83.48% ± 0.33%`** | **`57.35%`** | **`8.26%`** | **`14.74 h`** | `273.1` / `0.1` |

`Xiaoyang-L2-C1..C4` achieves **`+20.32 pp`** vs `Standard-AI` (`+8.90 pp` vs `Static-Chunk`, **`-71.61%`** hrs) in normal learners, and **`+26.81 pp`** vs `Standard-AI` (`+14.45 pp` vs `Static-Chunk`, **`-61.94%`** hrs) in adversarial lazy learners.

### 5.2 `L2-C2` Semantic Hallucination & L1-Calque Dual-Verifier Cascade (`N=10,000`/setting, `K_max=3`)

| Setting | Escaped Sem. (All / Cond.) | Escaped Calque (All / Cond.) | Distortion Red. | Abstain | Calls (`gen/v1/v2`) / Cost |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `unverified_llm_baseline` | `7.71% / 7.71%` | `14.88% / 14.88%` | `0.00%` | `0.00%` | `1.00 / 0.00 / 0.00` (`1.000`) |
| `v1_neural_only` | `0.67% / 0.713%` | **`6.58% / 7.000%`** | `51.22%` | `6.00%` | `1.39 / 1.39 / 0.00` (`1.732`) |
| **`primary_rho_035`** | **`0.47% / 0.523%`** | **`0.89% / 0.991%`** | **`60.75%`** | `10.18%` | `1.52 / 1.52 / 1.02` (`1.946`) |
| `duplicate_rho_100` (ctrl) | `0.85% / 0.920%` | `2.02% / 2.186%` | `62.58%` | `7.59%` | `1.43 / 1.43 / 0.98` (`1.838`) |

All `KC-L2-C2` criteria pass at `rho_tet=0.35` (`<0.80%` cond. sem., `<1.50%` cond. calque); the `rho_tet=1.00` duplicate-verifier control collapses cleanly above both thresholds.

### 5.3 `L2-C3` Federated DP Minority-L1 & **`C3-Hybrid-Partial` Resolution** (`M=15`)

- `IID 0%` & `Flat Null`: `cold_FPR = 0.0000`, `drift_trigger_rate = 0.0%`.
- `shift_10pct / 20pct / 40pct`: cold `F1 = 1.0000 ± 0.0000` (`FPR=0.0`); warm minority `S=15` `F1 = 0.9678 ± 0.1067` (`10%`), **`1.0000 ± 0.0000`** (`20%` & `40%`).
- **`L2-Hybrid-Partial` (`8` interference + `16` flat opaque items)**: `baseline_arith_BH_c050` fails (`flat_16_FPR = 0.0589`, `max = 0.1917`); replacing `BH` with **`BY` FDR (`arith_BY_c050`)** passes (`cold_F1 = 0.9920 ± 0.0169`, **`flat_16_FPR = 0.0039`**); **`arith_BY_c065 / c080 / c100`** achieve **`cold_F1 = 1.0000 ± 0.0000`, `flat_16_FPR = 0.0000`**. *(Honest diagnostic: 25% trimmed mean on binary rows collapses to `F1=0.3182, flat_FPR=1.0000` and must NOT be applied to binary vectors.)*

### 5.4 `L2-C4` Mature B1→C1 365-Day Collocation-Seed Maintenance (`m=6`, `N=360`)

| Policy | Hours/Yr (Saved) | `R_prod` Trans | `R_prod` Semi | `R_prod` Opaque | `Calque` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `atomic_no_compression` | `4.337 h` (`0.0%`) | `91.41%` | `91.30%` | `91.27%` | `5.86%` |
| `blind_ungated` (neg. ctrl) | `0.975 h` (`-77.52%`) | `88.57%` | **`45.26%`** | **`45.29%`** | `7.54%` |
| **`gated_fp0_with_spot`** | **`2.905 h` (`-33.02%`)** | `88.20%` | **`91.21%`** | **`91.25%`** | **`5.56%`** |
| `gated_fp5_with_spot` | `2.977 h` (`-31.36%`) | `88.36%` | `90.83%` | `91.45%` | `5.63%` |
| `gated_fp15_with_spot` *(honest miss)* | `2.845 h` (`-34.40%`) | `88.45%` | **`85.61%` (`-5.69 pp`)** | **`88.25%` (`-3.02 pp`)** | `5.80%` |

---

## 5.5 Sprint-3 Data-Driven Memory Digital Twin & Off-Policy Evaluation (`data/lab__l2_digital_twin_ope.json`)

Executed via `code/experiments/run_l2_digital_twin_ope.py` (`5.11 s`) using clipped IPS (`cIPS`), self-normalized IPS (`SNIPS`), and Doubly-Robust (`DR`) estimators with bootstrap 95% CIs across three real human L2 experiments:

| Corpus / Policy (`clip M=5`) | DR Error Capture `[95% CI]` ↑ | DR Errors/Sec `[95% CI]` ↑ | ESS (`Ratio`) / `Clip` |
| :--- | :---: | :---: | :---: |
| **`OSF:t7mj4`** (`23,058` test trials, `549` unseen MWEs): `Uniform-Static` | `0.05768 [0.05482, 0.06076]` | `0.07449 [0.07050, 0.07825]` | `23058.0 (100%)` / `0.0%` |
| **`OSF:t7mj4`**: `Frequency-Only` | `0.10679 [0.10031, 0.11405]` | `0.12864 [0.12005, 0.13760]` | `8979.6 (38.9%)` / `3.8%` |
| **`OSF:t7mj4`**: `Opacity-Aware` | `0.13543 [0.12612, 0.14446]` | `0.16321 [0.15171, 0.17441]` | `9053.2 (39.3%)` / `2.7%` |
| **`OSF:t7mj4`**: **`LexiChunk-v3-Priority`** | **`0.20738 [0.19578, 0.22118]` (`3.59x`)** | **`0.24739 [0.23333, 0.26441]` (`3.32x`)** | `8524.0 (37.0%)` / `3.6%` |
| **`OSF:75pwg`** (`168` test trials): `Uniform-Static` | `0.49405 [0.41071, 0.56548]` | `0.09622 [0.07703, 0.11979]` | `168.0 (100%)` / `0.0%` |
| **`OSF:75pwg`**: `Frequency-Only` / `EyeTRT-Diff` | `0.53804` / `0.55219` | `0.10702` / `0.08582` | `75.8` / `85.1` |
| **`OSF:75pwg`**: **`LexiChunk-v3-Priority`** | **`0.65930 [0.53740, 0.76917]`** | **`0.11458 [0.09398, 0.13385]`** | `116.7 (69.5%)` / `0.0%` |
| **`OSF:renwd`** (`120` test trials, small-N): `Uniform` | `0.54167 [0.45833, 0.62500]` | `0.01659 [0.01253, 0.02044]` | `120.0 (100%)` / `0.0%` |
| **`OSF:renwd`**: `Item-EB-Only` | **`0.66268 [0.48575, 0.84186]`** | `0.01717 [0.01240, 0.02377]` | `54.8 (45.6%)` / `0.0%` |
| **`OSF:renwd`**: `LexiChunk-v3-Priority` *(honest gap)* | `0.61339 [0.39734, 0.86016]` | **`0.01900 [0.01181, 0.02758]`** | `52.8 (44.0%)` / `3.3%` |

- **Causal AIPW/DR ATE (`OSF:75pwg` enhanced vs unenhanced)**: Form Recall **`+42.76 pp [29.90, 55.84]`**, Form Recognition **`+39.76 pp [26.81, 53.10]`**.
- **Honest OPE Boundary**: Clipped IPS/DR validates item-prioritization strictly within logged psycholinguistic support (known uniform propensity `pi_0=1/N` and randomized `TE=0.5`). Small-N `OSF:renwd` exhibits wide overlapping CIs (`ESS=52.8`). Novel interactive modes (`PSER-Slot`, `ASP-SyntaxEdit`, `Prod-RT-Ladder`) lie outside logged support and require prospective human RCTs.

---

## 6. Limitations, Untested Scopes & Known Vulnerabilities

1. **Observational vs. Interventional Causal Gap**: All real-data evaluations in Sections 3–4 test observational prediction, calibration, and descriptive parameters. None of the human datasets administered the interactive `L2-P1..P5` or `L2-C1..C4` loops; prospective randomized controlled trials in human L2 learners are required.
2. **Small-Sample Variance & Missing Pre-Test Signal**: `OSF:renwd` (`N_train=28` learners) exposes severe small-N overfitting in `Xiaoyang-L2-PreTest`; `DV:NXEJ0Z` Exp-2 has only `N=20` longitudinal learners.
3. **Simulated 365-Day `L2-C1..C4` Bounds**: `L2-C2` depends on the decorrelation `rho_tet <= 0.35` between neural and corpus verifiers, and `L2-C4` crosses the `-3.0 pp` `KC-L2-C4` safety boundary once opacity-gate false positives reach `15%`.
4. **Corpus Scope & L1–L2 Coverage**: Real-data validations cover English and Chinese MWEs; low-resource, agglutinative, and morphologically rich L2 pairs require independent calibration.
5. **Reproducibility**: All scripts referenced above execute end-to-end via `bash reproduce_all.sh --fast` (Exit 0).
