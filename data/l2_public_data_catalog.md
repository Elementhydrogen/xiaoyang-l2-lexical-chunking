# 外语词块记忆（LexiChunk L2）多源公开真实数据集目录

> **项目**：Project #2 · LexiChunk L2（Sprint-1）  
> **生成者**：`data-scout`（小样AI研究组）  
> **时间**：2026-12-21  
> **覆盖平台（7 大独立平台）**：GitHub、OSF、Harvard Dataverse、HuggingFace Datasets、Zenodo、Figshare、以及 SLA/心理语言学公开语料库（arXiv / PMC / NGSL / AFL / L2-ARCTIC / ICNALE / EFCAMDAT / ELP）。  
> **本地暂存与解析目录**：`/tmp/xiaoyang_l2_datasets/parsed/`（严格遵守不向仓库提交 >5 MB 原始文件的规则；完整机器可读元数据见 [l2_public_data_catalog.json](file:///home/cyrus/桌面/小样AI研究组-外语词块记忆范式-20261221/data/l2_public_data_catalog.json)）。

---

## 1. 立即可用的本地已下载并解析校验 L2 真实数据集（共 8 套来源 / 19 个解析表）

| 优先级 | 数据集 ID | 平台 | 样本规模（已实测解析） | 搭配/词块结构 | `RT` (反应时/阅读时) | L1/L2 语言对 | `User ID` | 多日/多阶段 | 许可证 | 本地路径 (`/tmp/xiaoyang_l2_datasets/parsed/...`) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **P0** | **`OSF:renwd`** L2 搭配声明性+非声明性知识 + LDT | OSF | `540` 形式回忆 + `540` 形式识别 + `540` 意义回忆 + **`2,448` LDT 试次**（36 人 × 15 搭配） | ✅ 医学/学术 L2 搭配 | ✅ `Reaction Time` (ms) | ✅ EFL 搭配 | ✅ `Participant Public ID` | ✅ 多阶段 | OSF 公开 | `osf_renwd_formrecall.csv`, `osf_renwd_formrecognition.csv`, `osf_renwd_meaningrecall.csv`, `osf_renwd_ldt_alltrials.csv` |
| **P0** | **`OSF:75pwg`** L2 搭配眼动阅读时间税 | OSF | `768` 形式回忆 + `768` 形式识别 + **`14,304` 眼动注视行**（64 人 × 12 搭配） | ✅ 目标搭配词 1/2 频次 | ✅ `Summed_TRT` + `First_pass_time` / `Total_reading_time` / `Rereading_time` | ✅ EFL 搭配 | ✅ `Participant` | ❌ | OSF 公开 | `osf_75pwg_form_recall.csv`, `osf_75pwg_form_recognition.csv`, `osf_75pwg_eyetracking.csv` |
| **P0** | **`DV:NXEJ0Z`** 中文 L2 词块形成与提取（2025） | Harvard Dataverse | Exp1: `64` 人（32 学习者 vs 32 母语者）；Exp2: `20` 人 × `T1..T4` | ✅ `SingleMWE` / `DualMWE` | ❌ | ✅ L2 Chinese | ✅ `Subj` | ✅ `T1..T4` | **CC0 1.0** | `dv_nxej0z_exp1_completion.csv`, `dv_nxej0z_exp1_access.csv`, `dv_nxej0z_exp1_learner_wm.csv`, `dv_nxej0z_exp2_*_t1_t4.csv` |
| **P1** | **`english-teaching-datasets`**（EnglishCue） | GitHub | **`429` 搭配 + `255` 习语 + `327` 短语动词 + `120` 易混词** | ✅ 含可分离性/CEFR/语义组 | ❌ | ❌ | ❌ | ❌ | **CC BY 4.0** | `gh_englishcue_collocations.csv`, `gh_englishcue_idioms.csv`, `gh_englishcue_phrasal_verbs.csv`, `gh_englishcue_confused_words.csv` |
| **P1** | **`DV:CEV5OA`** 短语动词与论元构式 | Harvard Dataverse | `327` 组 V+P 搭配 × `5` 语域频次 + COCA Top `200` MWV | ✅ `VERB` + `PARTICLE` | ❌ | ❌ | ❌ | ❌ | **CC0 1.0** | `../dv_cev5oa_pvs/PV_FREQS.xlsx`, `APPENDIX_A.xlsx` |
| **P1** | **`twnlp/lang8_hsk`** L2 中文母语负迁移改错 | HuggingFace | **`2,467` 对**平行错句→地道句（valid 切分） | ✅ 真实搭配/介词偏误 | ❌ | ✅ L1→L2 Chinese | ❌ | ❌ | **MIT** | `hf_lang8_hsk_valid.tsv` |
| **P1** | **`w3nabil/english-cefr-wordlist`** | HuggingFace | **`9,984` 词**（A1–C2 + 词性） | ❌ *(难度锚点)* | ❌ | ❌ | ❌ | ❌ | **MIT** | `hf_cefr_english_wordlist.csv` |
| **P2** | **`syeda-raisa/idiom_translation_final`** | HuggingFace | **`3,067` 对**跨语习语翻译 | ✅ 非透明习语 | ❌ | ✅ Bengali→English | ❌ | ❌ | **Apache-2.0** | `hf_idiom_translation_test.csv` |

---

## 2. 本次下载数据中直接观测到的真实人类 L2 陷阱证据（供 `@lead-lab` / `@lead-theory` 校准）

1. **`L2-04` 接受性–产出性不对称（`OSF:renwd` & `OSF:75pwg` 双重印证）**：
   - `OSF:renwd`（36 人 × 15 搭配）：`FormRecognition` 正确率 **`73.52%`**（中位 RT = **`6,468 ms`**） vs `FormRecall` 正确率 **`46.48%`**（**`-27.04 pp` 断崖**，中位 RT = **`34,706 ms`**，慢 **`5.37×`**）；`MeaningRecall` = `44.44%`（中位 RT = `86,995 ms`）；`LDT` 词汇判定正确率 `90.36%`（中位 RT = `806 ms`）。
   - `OSF:75pwg`（64 人 × 12 搭配）：`form_recognition` **`64.06%`** vs `form_recall` **`44.79%`**（**`-19.27 pp` 断崖**）；实测眼动总阅读时间税 `Summed_TRT` 中位数 = **`5,336 ms`**（范围 `794–21,404 ms`）。
2. **`L2-01` 工作记忆双任务超载对 L2 词块的打击远高于母语者（`DV:NXEJ0Z`）**：
   - `Exp.01 Completion`：学习者在单→双任务下 MWE 成绩从 **`0.747 → 0.568`（`-17.9 pp`）**，而母语者仅 **`0.913 → 0.900`（`-1.3 pp`）** — **L2 学习者的 WM 负荷惩罚是母语者的 `13.8×`**！
   - `Exp.01 Access`：学习者 MWE 从 `0.562 → 0.407`（`-15.5 pp`），单词从 `0.377 → 0.231`（`-14.6 pp`）。

---

## 3. 项目一可复用数据集与重启说明

- **诚实说明**：服务器重启后，项目一暂存目录 `/tmp/xiaoyang_datasets/` 已被系统清空；但以下**项目一已验证在线可达的 L2 相关源**可直接按项目一 `data/public_data_catalog.json`（只读）重新拉取复用：
  1. `DV:VAGUL0` MaiMemo 墨墨背单词 SSP-MMC（1.934 亿次中文-英语复习，`delta_t` 1–97 天，Dataverse 免鉴权 GET）。
  2. `DV:N8XJME` Duolingo HLR（1,285 万条语言学习痕迹）。
  3. `DV:8SWHNO` Duolingo SLAM 2018（`en_es`, `es_en`, `fr_en` token 级练习；本次单次 `-I` 超时，但项目一实测 `202`，且 GitHub `NYUCCL/duolingoSLAM` HTTP `200`）。
  4. `OSF:etv5y` 立陶宛语-英语配对遗忘曲线（8,550 行 + JOL）。
  5. `OSF:e28nw` SlimStampen 2018（205,639 条含 RT 大学生试次）。

---

## 4. 其余平台 HTTP 核验记录与 Sprint-2 新增本地解析 CSV（已全部校验）

### 4.1 Sprint-2 新增立即可用 L2 / MWE 大表（`/tmp/xiaoyang_l2_datasets/parsed/`，共 `22` 个解析文件）
| 优先级 | 数据集 ID | 平台 | 本地路径 | 规模与核心列 | 实测关键统计（供定理 1–4 与 `Xiaoyang-L2-v2` 标定） |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **P0** | **`OSF:t7mj4`** 汉语三字词块心理语言学数据库 | OSF | `osf_t7mj4_mix_rate_level_item.csv` (`1.59 MB`) | **`2,742` 词块 × `66` 列**：`MI_CCL, transparency_*, ambiguity_*, familiarity_*, concreteness_*, valence_*, arousal_*, Mean_RT_ms, Error_Rate, ccl_fre, strokes_whole` | **`r(transparency, RT) = -0.3704`**, **`r(transparency, Error_Rate) = -0.4070`**, `r(familiarity, RT) = -0.6060`, `r(ambiguity, RT) = -0.3697`, `r(MI_CCL, RT) = +0.1768` |
| **P0** | **`OSF:t7mj4`** 试次级 RT/ERR | OSF | `osf_t7mj4_clean_trials_rt_err.csv` (`9.78 MB`) | **`115,164` 试次**（`42` 人 × `2,742` 词块）× `15` 列：`ID, block_id, stim_id, string, lexicality, correct, trial_index, type, block1_key_resp.keys, block1_key_resp.corr, block1_key_resp.rt, acc_count, rt_ms, ZRT, logRT` | 全量试次级反应时与正确率：`acc_mean = 0.9454`, `rt_ms` `p50 = 623.4 ms`, `p95 = 1354.5 ms`（`min = 6.5`, `max = 64490.9`，仅存 `/tmp/`，不入仓库） |
| **P0** | **`DV:38OJR6`** Duolingo **STAPLE 2020** 多参考改写熵 | Harvard Dataverse | `duolingo_staple2020_summary.csv` | **`16,500` 条提示 × `8` 列**：`track, prompt_id, prompt_en, n_gold_refs, top_weight, weight_entropy_bits, top_ref, alt_refs_top3` | `en_pt` (`4,000`, 均值 `131.62` 参考/`H=5.186b`), `en_ja` (`2,500`, `342.38`/`H=7.496b`), `en_ko` (`2,500`, `280.16`/`H=7.060b`), `en_vi` (`3,500`, `55.63`/`H=4.053b`), `en_hu` (`4,000`, `62.86`/`H=4.427b`) |

### 4.2 其余平台 HTTP 核验记录
- **OSF（HTTP `200`）**：另发现 `OSF:9swya`、`OSF:ds4te`、`OSF:ypcvm`、`OSF:jdhuf`、`OSF:4acwz`。
- **Harvard Dataverse（HTTP `202`）**：另发现 `DV:RPAEOH`（短语动词具身特征 CC0）。
- **HuggingFace（`gated=False`，HTTP `200`）**：另发现 `UniversalCEFR/cefr_sp_en`（`3.35 MB`，CC-BY-NC-SA-4.0）、`aymansharara/IdiomX`、`Hebrish/Idiom-Sentences`。
- **Zenodo（元数据 `200` / 下载 `403`）**：`3975489`（Konbitzul MWEs，CC-BY-4.0）与 `5167248`（`RE_MWE_WSD.tsv`，CC-BY-4.0）页面/下载返回 `403`（未绕过）。
- **SLA / 心理语言学公开语料**：`newgeneralservicelist.com`（HTTP `200`）、`eapfoundation.com/vocab/academic/afl/`（HTTP `200`）、`psi.engr.tamu.edu/l2-arctic-corpus/`（HTTP `200`）、PMC 检索到 `31` 篇 `collocation + L2 + RT` 文献（含 `PMC13424393`, `PMC13295581`）、arXiv 检出 `CoAM` (`2412.18151v3`)。`ICNALE` 旧链接返回 `404`；`EFCAMDAT` 与 `ELP` 本次请求超时（`000ERR`）。
