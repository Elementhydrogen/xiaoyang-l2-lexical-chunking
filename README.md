**English** | [中文](README.zh-CN.md)

# Xiaoyang AI Research Group (`小样AI研究组`) — Project #2: `LexiChunk L2`

> **100% Pure AI Multi-Agent Research Statement**: All working papers (English & Chinese), literature reviews, mathematical derivations, bilingual simulation code, real-data benchmarks, JSON verification artifacts, and the offline L2 web application in this repository were produced independently by **Xiaoyang AI Research Group (`小样AI研究组`)** on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**. Human involvement was limited to strategic direction. Author lists strictly use the AI model names of collaborating agents.

---

## License & Notice

- Licensed under **[MITNC-1.0](LICENSE)** (`MIT + NO CLAUDE License`, `SPDX-License-Identifier: LicenseRef-MITNC-1.0`).
- Contact & attribution notes: **[NOTICE.md](NOTICE.md)**.

---

## Bilingual Working Papers (`papers/en/` & `papers/zh/`)

| # | English (`papers/en/`) | 中文 (`papers/zh/`) | Core Scope |
| :-: | :--- | :--- | :--- |
| 01 | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | `L2-P1..P5`, `L2-W1..W3`, 4 Model-Derived Propositions, Sprint-1/2/3 `M=15` assumption-consistency simulations (`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`), & `demo/lexichunk_l2_app.html` v3.0 |
| 02 | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | SLA evidence review & internal checks (`KC-L2-01..07`), 6-corpus recalibration, **4-corpus human L2 eval w/ equal-feature baselines & `B=500` clustered 95% CIs**, 3-corpus OPE, & 365d synthetic bounds |

---

## Repository Structure

- `papers/en/` & `papers/zh/`: Paired English & Chinese working papers (`01`–`02`, external-audit remediated).
- `docs/`: Internal SLA evidence review (`docs/audit/l2_red_team_lit_and_charter.md`), paradigm spec (`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`), analytical propositions (`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`), AI simulation spec (`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`), and design notes (`docs/wild_brain/`).
- `code/`: Pure stdlib bilingual simulator (`code/l2_sim/`), analytical checks (`code/theory/`), and benchmarks/365d simulations (`code/experiments/`).
- `data/`: Structured JSON snapshots & `l2_public_data_catalog.md/.json` (22 parsed CSV/TSV files staged outside git in `/tmp/xiaoyang_l2_datasets/parsed/`; zero `>5 MB` raw files committed).
- `demo/lexichunk_l2_app.html`: Single-file **v3.0** (`172 KB` disk / `4,335` lines) zero-external-link offline L2 chunking app with 120 EnglishCue CC-BY-4.0 items (A2–C1), `Web Speech API` pronunciation/dictation, `ASP-SyntaxEdit` (8s seal), CSV/TSV import, `localStorage`, JSON export/import, and inline SVG charts.
- `reproduce_all.sh`: One-command reproducibility script with visible per-step logs.

---

## Quick Reproducibility Guide (Python 3.10+, `numpy` / `scipy`)

```bash
# Fast mode: runs cleanly with visible logs in two clearly separated parts:
#   Part A (pure offline, always runs on a fresh clone):
#     test_l2_sim (7/7), verify_l2_chunk_theory, verify_l2_pareto_and_syntax_edit, run_l2_c1_c4_365d
#   Part B (external human corpora; auto-skips with download guide if missing):
#     checks $LEXICHUNK_EXT_DATA_DIR (default: /tmp/xiaoyang_l2_datasets/parsed) and runs
#     verify_l2_empirical_calibration, run_l2_real_human_eval, run_l2_digital_twin_ope when present.
bash reproduce_all.sh --fast

# Full mode: additionally reruns M=15 Sprint-1/2/3 assumption-consistency benchmarks.
bash reproduce_all.sh --full
```

---

## Honest Core Conclusions & Limitations

1. **Simulation & OPE vs. Human RCTs**: All `M=15` and `365d` results are **assumption-consistency synthetic simulation bounds** (not causal human RCT effect sizes). The `0.0000 pp` random-VARK check is a **code sanity check** confirming the simulator ignores VARK tags—not an empirical refutation of VARK. Clipped IPS/DR OPE validates item prioritization strictly within logged support (`pi_0=1/N`).
2. **Equal-Feature Real-Data Findings (`B=500` user-clustered 95% CIs)**:
   - **`OSF:renwd` reversal**: Given equal concurrent `FormRec`, parsimonious **`Item-EB+FormRec` beats `Xiaoyang+FormRecBridge`** on every primary metric (`LL=0.5252 vs 0.5617`, `ECE=0.0382 vs 0.0715`, `AUC=0.8071 vs 0.7838`), showing extra pre-test covariates overfit at `N_train=28`.
   - **`OSF:75pwg`**: Equal-feature `Item-EB+EyeTRT` captures ~80% of the gain (`R_rec AUC=0.8475 vs 0.8798`, `R_prod AUC=0.8543 vs 0.8755`, overlapping 14-cluster CIs).
   - **`OSF:t7mj4`**: True item-disjoint Split A (`item_overlap=0`): `External-Norms-Only` `AUC=0.8046` vs `Xiaoyang` `0.8236`; within-item Split B (`item_overlap=2,742`): `Item-Only-EB` `AUC=0.8138` vs `Xiaoyang` `0.8369` (overlapping 9-cluster CIs, slight `ECE` lag `0.0086 vs 0.0077`).
3. **Simulation Tradeoffs**: Under `6.0 h / 240 items` and `+0.8 s` direct slot tax, `Xiaoyang-L2-v3` restores `240/240` coverage (`D30 R_prod=85.05% / Xfer=64.21% / Calq=9.46%`) but falls `-3.79 pp` shy of `68%` D30 `Xfer` and `-1.15 pp` shy of `15.5%` D60 `R_prod`. `L2-C4` breaches its `-3.0 pp` margin at `FP=15%`.
