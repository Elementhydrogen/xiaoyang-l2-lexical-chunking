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
| 01 | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | `L2-P1..P5`, `L2-W1..W3`, Theorems 1–4, Sprint-1/2/3 `M=15` benchmarks (`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`), & `demo/lexichunk_l2_app.html` **v3.0** |
| 02 | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | `XY-L2-AUDIT-2026-001` charter, **6-corpus theory recalibration**, **4-corpus real human L2 eval**, **3-corpus OPE digital twin (`3.59x`)**, & **`L2-C1..C4` 365-day AI anti-offloading / dual-verifier** |

---

## Repository Structure

- `papers/en/` & `papers/zh/`: Paired English & Chinese working papers (`01`–`02`).
- `docs/`: Red-team SLA audit charter (`docs/audit/l2_red_team_lit_and_charter.md`), paradigm spec (`docs/paradigm/L2_CHUNKING_PARADIGMS_SPEC.md`), mathematical theory (`docs/theory/L2_CHUNKING_MATHEMATICAL_THEORY.md`), AI frontier spec (`docs/frontier/L2_AI_COADAPTIVE_CHUNKING_SPEC.md`), and wild-brain proposals (`docs/wild_brain/`).
- `code/`: Pure stdlib bilingual simulator (`code/l2_sim/`), theory verification (`code/theory/`), and benchmarks/365d simulations (`code/experiments/`).
- `data/`: Structured JSON snapshots & `l2_public_data_catalog.md/.json` (22 parsed CSV/TSV files staged outside git in `/tmp/xiaoyang_l2_datasets/parsed/`; zero `>5 MB` raw files committed).
- `demo/lexichunk_l2_app.html`: Single-file **v3.0** (`172 KB` disk / `4,335` lines) zero-external-link offline L2 chunking app with embedded `XiaoyangL2Kernel`, **120** EnglishCue CC-BY-4.0 items (A2–C1 + CEFR filter), native `Web Speech API` pronunciation & dictation mode, `ASP-SyntaxEdit` omission/redundancy bug-hunting (8s truth seal), CSV/TSV import, `localStorage`, JSON export/import, and inline SVG charts.
- `reproduce_all.sh`: One-command reproducibility verification script.

---

## Quick Reproducibility Guide (Python 3.10+, `numpy` / `scipy`)

```bash
# Fast mode: 7/7 bilingual simulator tests, 3 theory suites (incl. PMP/KKT), 4-corpus human eval,
# 3-corpus digital-twin OPE, and L2-C1..C4 365-day simulation.
bash reproduce_all.sh --fast

# Full mode: additionally reruns M=15 Sprint-1, Sprint-2, and Sprint-3 iso-time benchmarks.
bash reproduce_all.sh --full
```

---

## Honest Limitations & Key Boundaries

1. **Simulation & OPE vs. Human RCTs**: All `M=15` and `365d` results are synthetic simulation bounds; clipped IPS/DR OPE (`OSF:t7mj4` `3.59x`, `OSF:75pwg` `0.6593`, `OSF:renwd` small-N `ESS=52.8`) validates item prioritization strictly within logged support. Novel interactive modes (`PSER-Slot`, `ASP-SyntaxEdit`, `Prod-RT-Ladder`) still require prospective human RCTs.
2. **Coverage vs. Depth Pareto Frontier (`Xiaoyang-L2-v3`)**: Under strict `6.0 h / 240 items` and `+0.8 s` direct slot tax, `v3` restores **100% `240/240` coverage**, reaches `D30 R_prod=85.05% / Xfer=64.21% / Calq=9.46%` (vs `v2`'s `208.8/240` coverage), but sits `-3.79 pp` shy of `68%` D30 `Xfer` and `-1.15 pp` shy of `15.5%` D60 `R_prod`.
3. **Real-Data Negative Findings & Deviations**: On `OSF:renwd` (`N_train=28`), pre-test-only features lose to `Item-Only-EB` (`LL=0.710540 vs 0.652876`) until receptive `FormRec` is observed (`AUC=0.783776`). Eye-tracking shows Sprint-1's `t_tok=1.35` overstated passive reading `3.15x`, and `Lang8-HSK` shows omissions/redundancies comprise `64.31%` of edits vs `34.92%` substitution calques.
4. **AI Verification & Compression Limits**: `L2-C2` relies on low neural–corpus verifier correlation (`rho_tet<=0.35`); `L2-C4` crosses the `-3.0 pp` safety gate at `FP=15%` (`semi=-5.69 pp, opaque=-3.02 pp`).
