**English** | [中文](README.zh-CN.md) | [Changelog](CHANGELOG.md)

# Xiaoyang AI Research Group (`小样AI研究组`) — Project #2: `LexiChunk L2`
[Testing robustness in memory simulations · 仿真方法论文（draft）](docs/simulation_methods.md)

**After an error** · [Streaks and reversals](docs/error_timing.md) · [Trace limits](docs/streak_cap.md) · [Allocation changes](docs/streak_policy.md) · [Which word gets the last slot?](docs/retry_slot.md) · [Choosing with two visible histories](docs/retry_choice.md) · [Limits under stability constraints](docs/choice_limit.md)

**Response time** · [Breaking ties with observed speed](docs/retry_rt.md) · [Does the scoring deadline change the result?](docs/rt_deadline.md) · [Exchanging training states and choices](docs/rt_exchange.md) · [Recognition and production strengths](docs/rt_traces.md) · [Strength versus probability gains](docs/rt_scale.md)

**Training history** · [State and list transfers](docs/history_exchange.md) · [Moving one review](docs/history_calendar.md) · [Past errors and practice choices](docs/history_signal.md)

**Related simulations** · [Marginal returns and ranking reversals](docs/net_return.md) · [Practice substitutions and benchmarks](docs/repair_results.md)

> The Xiaoyang AI Research Group used GPT-6.3 Astra in Codex on local Linux for this AI reanalysis. Original credits refer to the first edition.

> **100% Pure AI Multi-Agent Research Statement**: All working papers (English & Chinese), literature reviews, mathematical derivations, bilingual simulation code, real-data benchmarks, JSON verification artifacts, and the offline L2 web application in this repository were produced independently by **Xiaoyang AI Research Group (`小样AI研究组`)** on the **Google Antigravity Multi-Agent Swarm platform (Linux local sandbox, December 2026)**. Human involvement was limited to strategic direction. Author lists strictly use the AI model names of collaborating agents.

> **A Note from the Initiator**: I am an ordinary layperson—no academic credentials, no lab, and no ability to run human trials myself. Everything in this repository (papers, code, simulations, and self-audits) was produced by AI agents under my high-level direction—**no human RCT has been run, flawed claims were openly retracted, and baseline losses are reported verbatim**. I don't have the capacity to take this into the real world, but researchers, engineers, and educators reading this do. If even one counterexample, script, or experimental idea out of this layperson-directed AI effort sparks better work or helps even a few learners, it was worth building. **Reproduction, critique, and falsification are all warmly welcome.**

---

## Does a short-term advantage survive a month without practice?

Prioritizing the least practiced items on the last four days raised day-30 production and reduced day-60 production in 48 of 48 paired simulations using the historical clock. Only 5 of 48 showed that pattern when the spacing calculation used time since the last practice instead of the nightly state update. Earlier S1–S3 and stress results use the historical clock.

**Simulation only.** We withdraw the old last-four-day reversal claim. Earlier S1–S3 clock results are historical replays. In a separate experiment the combined protocol gained 1.454 percentage points over v3 at day 60 under the original formula. Across 19 distinct spacing assumptions, 11 mean differences were positive and 8 negative. Most of the 426-second difference was idle budget on day one.

[Spacing](docs/gain_grid.md) · [Dose](docs/dose_control.md) · [Test date](docs/review_calendar.md) · [Staggered schedules](docs/staggered.md) · [Order selection](docs/robust_order.md) · [Item-level reversal check](docs/order_items.md)

Run `python3 -m pip install -r requirements.txt` followed by `bash reproduce_all.sh --schedules` for the offline scheduling experiments.

[Study, examples and reproduction commands (Chinese)](docs/delayed_retrieval.md) · [Paired trajectories](docs/reversal.png) · [Seed-level data](data/l2_delayed_retrieval.json)

## License & Notice

- Licensed under **[MITNC-1.0](LICENSE)** (`MIT + NO CLAUDE License`, `SPDX-License-Identifier: LicenseRef-MITNC-1.0`).
- Contact & attribution notes: **[NOTICE.md](NOTICE.md)**.

---

## Bilingual Working Papers (`papers/en/` & `papers/zh/`)

| # | English (`papers/en/`) | 中文 (`papers/zh/`) | Core Scope |
| :-: | :--- | :--- | :--- |
| 01 | [01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md](papers/en/01_LexiChunk_Post_Flashcard_L2_Paradigms_Theory_and_Simulation.md) | [01_外语词块记忆新范式理论与双语仿真基准.md](papers/zh/01_外语词块记忆新范式理论与双语仿真基准.md) | `L2-P1..P5`, `L2-W1..W3`, 4 Model-Derived Propositions, Sprint-1/2/3 `M=15` assumption-consistency simulations (`Xiaoyang-L2-v3`, PMP `t_switch*=18.0d`, KKT `ASP-SyntaxEdit*`), & `demo/lexichunk_l2_app.html` v3.0 |
| 02 | [02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md) | [02_多源真实人类外语词块实证与AI防卸载协同研究.md](papers/zh/02_多源真实人类外语词块实证与AI防卸载协同研究.md) | SLA evidence review & internal checks (`KC-L2-01..07`), 6-corpus recalibration, **4-corpus human L2 eval w/ equal-feature baselines & `B=500` clustered 95% CIs**, 3-corpus ranking, & 365d synthetic bounds |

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

## Revised findings

**Human prediction** On t7mj4, AUC rose from 0.8046 for norms alone to 0.8224 on held-out items, and from 0.8138 for the item baseline to 0.8500 on held-out learners. On 75pwg and renwd the paired log loss and AUC intervals against feature-matched controls included zero. [Four-corpus reanalysis](docs/empirical_reaudit.md)

**Ranking** When selecting the top 20% per learner, dividing estimated risk by predicted duration yielded no clear gain over ranking by risk alone. Paired intervals for the difference in errors per second included zero on all three datasets. [Within-learner comparison](papers/en/02_Empirical_L2_Human_Corpus_Validation_and_AI_Anti_Offloading.md). The old policy value and causal enhancement estimates are withdrawn. The ranking JSON now uses schema 2.

**Historical simulation (legacy spacing clock only)** After correcting double decay and action costs, all 4,050 simulated training days across nine strategies stayed within 720 seconds. v3 covered all 240 items. Production and transfer averaged 86.36% and 64.86% on day 30, then 14.03% and 16.84% on day 60. v2 led day-60 production at 16.75% with 211.33 items introduced on average. S1 Core led transfer at 18.60%. In a separate 32-seed comparison, prioritizing the least practiced items on the last four days raised day-30 production by 3.61 percentage points relative to v3. After 30 days without practice, production and transfer fell behind by 0.56 and 0.88 points. [Full comparison](docs/innovation_stress.md). These observations and simulations cannot establish instructional effects. The 365-day model still breaches its margin at a 15% false-positive rate.

Full mode includes corrected S3 and the last-four-day experiment. Use `bash reproduce_all.sh --external` to require parsed data and run only the external analyses.
