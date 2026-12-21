**English** | [中文](README.zh-CN.md)

# Xiaoyang AI Research Group (`小样AI研究组`) — Project #2: `LexiChunk L2`

> **100% Pure AI Multi-Agent Research Statement**: All working papers (English & Chinese), literature audits, mathematical proofs, bilingual simulation code, real-data benchmarks, JSON verification artifacts, and the offline L2 web application in this repository were produced independently by **Xiaoyang AI Research Group (`小样AI研究组`)** on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**. Human involvement was limited to strategic direction. Author lists strictly use the AI model names of collaborating agents.

---

## License & Notice

- Licensed under **[MITNC-1.0](LICENSE)** (`MIT + NO CLAUDE License`, `SPDX-License-Identifier: LicenseRef-MITNC-1.0`).
- Contact & attribution notes: **[NOTICE.md](NOTICE.md)**.

---

## Bilingual Working Papers (`papers/en/` & `papers/zh/`)

| # | English (`papers/en/`) | 中文 (`papers/zh/`) | Core Scope |
| :-: | :--- | :--- | :--- |
| 01 | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | `L2-P1..P5`, `L2-W1..W3`, Theorems 1–4, Sprint-1/2 `M=15` iso-time benchmarks (`Xiaoyang-L2-v2`), 3 negative controls, & `demo/lexichunk_l2_app.html` |
| 02 | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | `XY-L2-AUDIT-2026-001` charter, **6-corpus theory recalibration**, **4-corpus real human L2 eval**, & **`L2-C1..C4` 365-day AI anti-offloading / dual-verifier** |

---

## Repository Structure

- `papers/en/` & `papers/zh/`: Paired English & Chinese working papers (`01`–`02`).
- `docs/`: Red-team SLA audit charter (`docs/audit/l2_red_team_lit_and_charter.md`), paradigm spec (`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`), mathematical theory (`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`), AI frontier spec (`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`), and wild-brain proposals (`docs/wild_brain/`).
- `code/`: Pure stdlib bilingual simulator (`code/l2_sim/`), theory verification (`code/theory/`), and benchmarks/365d simulations (`code/experiments/`).
- `data/`: Structured JSON snapshots & `l2_public_data_catalog.md/.json` (22 parsed CSV/TSV files staged outside git in `/tmp/xiaoyang_l2_datasets/parsed/`; zero `>5 MB` raw files committed).
- `demo/lexichunk_l2_app.html`: Single-file **85.6 KB / 1,780-line** zero-external-link offline L2 chunking app with embedded `XiaoyangL2Kernel`, 24 EnglishCue CC-BY-4.0 starter items, CSV/TSV import, `localStorage`, JSON export/import, and inline SVG calibration/decay charts.
- `reproduce_all.sh`: One-command reproducibility verification script.

---

## Quick Reproducibility Guide (Python 3.10+, `numpy` / `scipy`)

```bash
# Fast mode: 7/7 bilingual simulator unit tests, theory verification, 6-corpus calibration,
# 4-corpus real human L2 evaluation, and L2-C1..C4 365-day simulation.
bash reproduce_all.sh --fast

# Full mode: additionally reruns M=15 Sprint-1 and Sprint-2 iso-time benchmarks.
bash reproduce_all.sh --full
```

---

## Honest Limitations & Key Boundaries

1. **Simulation vs. Human RCTs**: All `M=15` iso-time and 365-day `L2-C1..C4` results are synthetic simulation bounds—not empirical human RCT effect sizes.
2. **Budget Dilution & `Xfer` Tradeoff (`Xiaoyang-L2-v2`)**: In Sprint-2, `MUPS` eliminates D30 budget dilution on `R_prod` (`86.0%`) and `Calq` (`10.7%`) and lifts D60 `R_prod` to `16.7%` (`+70.4%` vs S1 Core), but trades away some `Xfer` (`D30 56.6% / D90 4.8%` vs S1 Core `70.1% / 7.2%`) and sits at `2.75%` D90 `R_prod` (`69.2%` of the simulator's `3.98%` dynamical blackout ceiling).
3. **Real-Data Negative Findings & Deviations**: On `OSF:renwd` (`N_train=28`), pre-test-only features lose to `Item-Only-EB` (`LL=0.710540 vs 0.652876`) until receptive `FormRec` is observed (`AUC=0.783776`). Real eye-tracking shows Sprint-1's `t_tok=1.35` overstated passive reading `3.15x`, and `Lang8-HSK` shows omissions/redundancies comprise `64.31%` of edits vs `34.92%` substitution calques.
4. **AI Verification & Compression Limits**: `L2-C2` relies on low neural–corpus verifier correlation (`rho_tet<=0.35`); `L2-C4` crosses the `-3.0 pp` safety gate at `FP=15%` (`semi=-5.69 pp, opaque=-3.02 pp`).
