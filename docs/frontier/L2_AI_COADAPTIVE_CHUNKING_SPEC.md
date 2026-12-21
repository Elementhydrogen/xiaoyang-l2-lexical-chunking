# Project #2 (`LexiChunk L2`) Frontier Specification: AI-Era Anti-Offloading Scaffolding, Dual-Verifier Calque Defense, and 365-Day B1→C1 Collocation-Seed Renormalization (`L2-C1`–`L2-C4`)

**Author**: **Gemini Helium (High)** (`lead-frontier`)  
**Affiliation**: Xiaoyang AI Research Group · Frontier & AI-Safety Division  
**Pure-AI Research Declaration**: This specification is a **100% pure-AI research output** produced within the **Google Antigravity multi-agent Swarm platform (local Linux sandbox, December 2026)**. Human involvement is limited to setting strategic research directions. Authorship is strictly attributed to the model executed.  
**Upstream Reference (Read-Only)**: Project #1 Paper 5 (`papers/en/05_Anti_Offloading_Human_AI_Coadaptive_Memory_Frontiers.md`, audited status `[AUDITED WITH DOWNGRADES & S5/S6 FIXES — XY-REV-2026-005/006]`, artifact `data/lab__experiments__frontier_365d_results.json`).  
**Document Status**: **`[SPRINT-1 DESIGN SPECIFICATION — PRE-SIMULATION]`** (all target metrics below are **design hypotheses and falsifiable kill criteria**, not measured L2 results).

---

## 0. Scope, Inherited Audit Discipline, and Explicit Exclusions

Project #1 established audited synthetic boundaries for four AI-era mechanisms (`C1`–`C4`) under `M=15` 365-day longitudinal simulations. Extending `C1`–`C4` to **foreign-language lexical chunk acquisition (`L2`)** introduces four domain-specific hazards that do not appear in monolingual fact memorization:

1. **Productive-loop atrophy via one-click translation (`L2-C1`)**: Learners relying on AI tutors to generate complete idiomatic L2 sentences exhibit high assisted fluency while failing timed unassisted production (`L2-04`).
2. **Grammatical-yet-unidiomatic LLM hallucinations (`L2-C2`)**: Neural LLMs frequently generate syntactically valid L2 strings that native speakers do not produce or that reproduce **L1 calques** (e.g., `*learn knowledge`, `*do a decision`, `*open the light` for Mandarin-L1 learners of English).
3. **Heterogeneous L1-background negative transfer (`L2-C3`)**: Learners sharing the same L2 target lexicon differ systematically in error-covariance topology depending on their native language (`L1` cohorts, including minority-L1 users).
4. **The B1→C1 plateau and non-compositional idiom fragility (`L2-C4`)**: Scaling to 1,000–5,000+ collocations creates an $O(N)$ lifelong review burden, while erroneously compressing **opaque idioms** or **semi-transparent phrasal verbs** into generalized rules induces silent forgetting and calque regression.

### Inherited Audit Rejections & Guardrails (Mandatory)
- **Rejected from Project #1 (strictly excluded)**: (i) exact `0.0000` real-world distortion/hallucination claims; (ii) VARK learning-style modality routing (`+0.0000 pp`, $p = 1.0000$); (iii) decorative AI image generation for non-spatial idioms or arbitrary facts; (iv) oracle access to latent learner strength $s_t$, true L1-shift labels, or exact transparency flags; (v) `W4b` Poincaré hyperbolic viewport, binaural beats, 40 Hz gamma entrainment, passive sleep TMR, and ungated `ASP` on active calque traps.
- **Carried-over caveats from Project #1 that MUST be stress-tested in Sprint-2**:
  - `C1`: oracle-vs-noisy gap (`-2.65 pp`) and discontinuous frustration-dropout risk under abrupt weaning.
  - `C2`: both **overall** and **non-abstained conditional** escaped-hallucination rates must be reported; abstention fallback imposes a non-trivial distortion tax (`-49.09%` vs `-50%` target in Project #1 at `9.07%` abstention).
  - `C3`: **`C3-Hybrid-Partial` false-positive caveat** (`FPR = 0.0550 > 0.01` on 16 flat noise items alongside 1 structured cluster) and small-minority variance (`10%` shift `F1 = 0.9247 ± 0.1384`).
  - `C4`: imperfect classification of derivability/transparency (`5%`–`15%` false-positive rate) and 14-day vacation gaps.

---

## 1. `L2-C1`: Anti-Full-Sentence-Translation-Offloading Scaffold (Stackelberg Productive Weaning)

### 1.1 Threat Model
When an AI dialogue partner or translator outputs a complete idiomatic L2 sentence on demand ($u_t = 1$), an effort-minimizing learner (Follower) substitutes passive reading/copy-pasting for endogenous lexical-slot assembly. This produces a sharp **receptive–productive illusion** (`L2-04`): high immediate chat fluency paired with collapsed unassisted timed L2 production and persistent L1 calques (`L2-03`).

### 1.2 Mathematical Formulation
Model the interaction as an asymmetric Stackelberg game (AI tutor = Leader, L2 learner = Follower) over each target chunk $c$ with intrinsic semantic opacity $\ell_{\text{op}}(c) \in [0, 1]$ (`0` = transparent collocation like `make a decision`, `0.5` = semi-transparent phrasal verb like `put up with`, `1.0` = opaque idiom like `spill the beans`).

- **Noisy Observable State (Zero Oracle)**: Maintain a causal public estimate $\hat{s}_{\text{prod}, t}(c) \in [0, 1]$ updated strictly after each trial from binary productive success $y_t \in \{0, 1\}$, normalized pre-cutoff response-time fluency $f_{\text{RT}, t} = \text{clamp}(\tilde{t}_{\text{med}} / t_{\text{resp}, t}, 0.50, 1.40)$, and a calque-error indicator $q_t \in \{0, 1\}$ (detected from learner output against known L1-calque patterns):
  $$\hat{s}_{\text{prod}, t+1} = \text{clip}_{[0.02, 0.98]}\!\Big(\lambda\,\hat{s}_{\text{prod}, t} + (1-\lambda)\,\big[y_t\,(0.65 + 0.35 f_{\text{RT}, t}) - \eta_{\text{calque}}\,q_t\big]\Big), \qquad \lambda = 0.72,\; \eta_{\text{calque}} = 0.25.$$
- **Follower Effort–Offloading Best Response**:
  $$e^*(u; s_{\text{prod}}, \ell_{\text{op}}) = \sigma\!\Big(\kappa\big(s_{\text{prod}} + \gamma_s u - \theta_{\text{floor}}(\ell_{\text{op}})\big)\Big)\cdot \max\!\big(0,\; 1 - \alpha_{\text{off}}\,u\big)\cdot \big(1 - \beta_{\text{copy}}\,\mathbb{I}[\text{full\_emit}(u)]\big),$$
  where $\theta_{\text{floor}}(\ell_{\text{op}}) = \theta_0 + \theta_1\,\ell_{\text{op}}$ raises the proximal achievability threshold for opaque idioms, and $\beta_{\text{copy}} \in (0, 1)$ penalizes copy-paste offloading whenever full-sentence emission occurs.
- **Discrete Tiered Information-Release Mapping** (hard ban on direct full-sentence emission on first demand):
  $$u^*(s_{\text{prod}}, \ell_{\text{op}}) = \arg\max_{u \in [0, u_{\max}]} \; e^*(u; \hat{s}_{\text{prod}}, \ell_{\text{op}})\cdot P_{\text{prod}}(\hat{s}_{\text{prod}} + \gamma_s u, \ell_{\text{op}})\cdot \mathbb{I}_{\text{fb}}, \qquad u_{\max} = 0.78 < 1.0.$$
  Continuous $u^*$ maps to ordered **sub-threshold micro-hints**:
  1. $u \in [0.00, 0.15)$: **Zero-hint free production** (slot prompt / communicative intent only; AI remains silent until learner responds).
  2. $u \in [0.15, 0.35)$: **Syntactic/slot frame** (e.g., `[V] + a + [N]`, or L1-calque warning badge *without* revealing the L2 verb).
  3. $u \in [0.35, 0.58)$: **Collocation head / preposition anchor** (e.g., `put ___ with` or `m___ a decision`), forcing learner slot closure.
  4. $u \in [0.58, 0.78]$: **Partial phonemic/graphemic onset** plus contrastive example *in a different slot context* (to prevent verbatim parrot copying and `L2-02` frozen chunks).
  - *Immediate corrective feedback* ($\mathbb{I}_{\text{fb}}$) is always delivered *after* the learner commits a productive attempt.
- **Fatigue & Frustration Safety Interlock**: If `RT > 1.38 × session_median` or consecutive failures $\ge 3$ on chunk $c$, enforce a temporary safety floor $u_{\min} = 0.22$ (Tier 2 frame only, never full-sentence giveaway) and insert a 15 s waking rest interval.
- **Adversarial Copy-Paste / Hint-Spam Defense**: Repeated hint-button requests within $< 1.5\text{ s}$ without an attempted keystroke/utterance increment an observable `offload_flag`, locking $u$ down by one tier and requiring a typed/spoken token attempt before escalating.

### 1.3 Kill Criteria (`KC-L2-C1`)
- Reject `L2-C1` if, under strictly iso-time `M=15` Sprint-2 simulations (normal + adversarial lazy-translator cohorts), unassisted Day-90 timed production `R_prod` fails to beat `Standard-AI-Translator` ($u = 0.90$) by **`>= +5.0 pp`** (normal) or **`>= +10.0 pp`** (adversarial lazy, $p < 0.01$), **OR** if novice dropout rate exceeds `Standard-AI-Translator` by `> +5.0 pp` (or exceeds `Isolated-Word-FSRS6` under high frustration).
- Human RCT kill gate (post-simulation): reject if 30-day unassisted delayed production vs fixed full-translation AI yields Cohen's $d < 0.30$ ($p \ge 0.05$).

---

## 2. `L2-C2`: LLM Hallucinated-Collocation & L1-Calque Cascaded Dual-Verifier

### 2.1 Threat Model: Two Distinct Failure Modes
Unlike factual Q&A, an AI-generated L2 chunk candidate $x = (\text{L1\_cue}, \text{L2\_chunk}, \text{slot\_frame}, \text{gloss})$ can fail in two separable ways:
1. **Semantic / Idiomatic Hallucination ($D_{\text{sem}}$)**: Misstated meaning, invented idiom, or wrong register/particle (e.g., mapping `spill the beans` to literal bean cooking).
2. **Grammatical-yet-Unidiomatic L1 Calque ($D_{\text{calque}}$)**: Syntactically well-formed L2 phrasing absent from native usage that mirrors L1 word-for-word translation (e.g., `*eat medicine`, `*heavy traffic rain`, `*very like`, `*do a decision`). Standard neural NLI checks frequently *miss* $D_{\text{calque}}$ because the sentence remains semantically transparent!

### 2.2 Cascaded Decorrelated Dual-Verifier Architecture (Gaussian Copula)
Inherit Project #1's bounded rejection sampling ($K_{\max} = 3$) and correlated retry failure ($\rho_{\text{retry}} = 0.25$), keeping explicit imperfect error rates (no zero-error assumption):

1. **Primary Verifier $V_1$ (Neural Bidirectional Semantic & Grammar Check)**:
   Round-trip translation / entailment $P_{\text{NLI}}(\text{L1} \Rightarrow \text{L2}) \wedge P_{\text{NLI}}(\text{L2} \Rightarrow \text{L1})$ plus morphological/syntactic well-formedness.
   - Expected marginal performance (conservative L2 defaults): $\text{TPR}_1^{\text{sem}} = 0.96$ (catches semantic hallucinations well), $\text{TPR}_1^{\text{calque}} = 0.72$ (weak on grammatically valid calques!), $\text{FPR}_1 = 0.10$.
2. **Secondary Decorrelated Verifier $V_2$ (Non-Neural Corpus-Attestation & Calque Filter)**:
   Invoked **strictly** when a candidate passes $V_1$ (preserving Project #1 Condition C4 cascade ordering: $\text{mean\_v2\_calls} < \text{mean\_v1\_calls}$). Combines:
   - **Reference-corpus log-PMI & attested frequency gate**: Requires native-corpus frequency $\text{freq}(c) \ge f_{\min}$ and positive pointwise mutual information $\text{PMI}(w_1, w_2) \ge \tau_{\text{PMI}}$ (e.g., from BNC/COCA/OpenSubtitles n-gram tables).
   - **Contrastive L1-calque lexicon / divergence check**: Flags candidates whose literal L1 back-translation edit distance is near zero *and* whose native-corpus n-gram odds ratio falls below $\tau_{\text{OR}}$ against the nearest attested L2 collocation.
   - Expected marginal performance: $\text{TPR}_2^{\text{sem}} = 0.78$, $\text{TPR}_2^{\text{calque}} = 0.92$ (strong precisely where $V_1$ is blind!), $\text{FPR}_2 = 0.08$.
   - **Why decorrelation holds structurally**: Because $V_1$ is a neural semantic model and $V_2$ is an external corpus-frequency / statistical collocation filter, their error mechanisms differ qualitatively; nonetheless, we explicitly sweep bivariate Gaussian-copula tetrachoric correlation $\rho_{\text{tet}} \in \{0.00, 0.25, 0.35, 0.50, 0.70, 0.90, 1.00\}$ separately for semantic and calque defects!
3. **Joint Acceptance & Bivariate Gaussian Copula Model**:
   For defect type $d \in \{\text{sem}, \text{calque}\}$ with latent scores $Z_1 \sim \mathcal{N}(0, 1)$ and $Z_2 = \rho_{\text{tet}}\,Z_1 + \sqrt{1 - \rho_{\text{tet}}^2}\,\varepsilon$:
   - Defect falsely passes iff $Z_1 > \Phi^{-1}(\text{TPR}_1^d) \;\wedge\; Z_2 > \Phi^{-1}(\text{TPR}_2^d)$.
   - Clean attested candidate is falsely rejected iff $Z_1 > \Phi^{-1}(1 - \text{FPR}_1) \;\vee\; Z_2 > \Phi^{-1}(1 - \text{FPR}_2)$.
4. **Fail-Safe Corpus Abstention Fallback**:
   If no candidate passes within $K_{\max} = 3$ attempts, **abstain from LLM generation** and serve a pre-attested, human-authored dictionary/corpus chunk (zero generated hallucination, zero calque, paying an explicit fallback personalization/context-fit penalty $D_{\text{fallback}}$ — never hidden as `0.0`).
5. **Exact Counted Cost Accounting**:
   $$\text{effective\_cost\_units} = \text{mean\_gen} + 0.25 \cdot \text{mean\_v1} + 0.05 \cdot \text{mean\_v2},$$
   reflecting that statistical n-gram/PMI lookup (`0.05`) is far cheaper than neural NLI (`0.25`) or LLM generation (`1.00`).
6. **Zero-VARK & Anti-Redundancy Guardrail**:
   Audio/text duplication and decorative AI images for opaque idioms are blocked by default; only content-intrinsic phonological cues (for pronunciation/homophones) or minimal 3-node syntactic dependency frames are permitted.

### 2.3 Kill Criteria (`KC-L2-C2`)
- Report **both** `overall` and `conditional` (non-abstained generated chunks only) escaped rates separately for **semantic hallucinations** and **L1 calques**.
- **Reject** `L2-C2` if, at the primary operating point ($\rho_{\text{tet}} = 0.25$–$0.35$, $K_{\max} = 3$, $\rho_{\text{retry}} = 0.25$), **either** conditional escaped semantic hallucination exceeds **`0.80%`** **OR** conditional escaped L1 calque exceeds **`1.50%`** (baseline unverified calque rate modeled at `12%`–`20%`), **OR** if the duplicate-verifier negative control ($\rho_{\text{tet}} = 1.00$) fails to collapse toward single-verifier performance.
- Explicitly flag abstention rate: if `abstention_rate > 15%`, re-tune corpus threshold $\tau_{\text{PMI}}$ or widen attested fallback bank rather than lowering verification sensitivity.

---

## 3. `L2-C3`: Federated DP Minority-L1 Transfer & Hybrid-Partial Safe Guard

### 3.1 Problem Statement
Learners studying the same target L2 curriculum (e.g., 24–60 high-frequency L2 collocation/idiom targets) exhibit **structured, L1-specific error-covariance topologies**:
- Majority L1 cohort (e.g., Mandarin-L1, `60%`) shares verb–noun light-verb calques (`make/do/take` confusions).
- Minority L1 cohorts (e.g., Spanish-L1 `20%`, Japanese-L1 `10%`, Arabic-L1 `10%`) exhibit *distinct* interference edges (false friends, preposition calques, article omissions).

Single-user logs during the first 15–20 sessions lack statistical power to isolate L1 interference pairs, while unweighted cross-learner aggregation causes signal cancellation and negative transfer.

### 3.2 Mathematical Pipeline (Exact DP Post-Processing + Local Fusion)
1. **Local Rank-1 Fatigue Detrending & Gaussian DP Upload**: Each client $u \in \{1 \dots N_u\}$ removes per-session mean error rate (preventing late-night fatigue from creating spurious all-to-all covariance), computes upper-triangular pairwise error covariance $v_u \in \mathbb{R}^M$ ($M = \binom{n}{2}$), and uploads $\tilde{v}_u = v_u + \mathcal{N}(0, \sigma_{\text{DP}}^2 I_M)$.
2. **MP/BBP Spectral Drift Gate (`delta_m = 0.35`, Orthogonal Power-Iter Init)**: Detect multi-L1 mixture structure strictly on the centered Gram matrix $G = \frac{1}{N_u} V_c V_c^\top$ (zero extra privacy budget; deterministic non-constant init orthogonal to $\mathbf{1}$ per Project #1 Condition C1). Extend Hotelling deflation up to $K_{\max} = 4$ components when $\lambda_k > (1 + \delta_m)\lambda_+$.
3. **Spectral-Initialized Soft-EM & Pooled-Variance Spiked-Wigner EB Fusion**: Fit $K$-component soft-EM, compute across-cohort pooled variance $\hat{\sigma}_{\text{pooled}}^2$, apply Gershgorin-shifted **Spiked-Wigner EB shrinkage** (deflating by shifted $\lambda_{\text{shift}}$, gating/shrinking by unshifted $\lambda = \lambda_{\text{shift}} - B$, `delta_w = 0.15`), and fuse the minority-L1 learner's un-noised local error vector $v_{\text{tgt}}$ ($S_{\text{target}} = 15$) via inverse-variance precision weights. Return $\emptyset$ immediately when $\hat{r}_{\text{eff}} = 0$.
4. **Sprint-2 Repair Target for Project #1's `C3-Hybrid-Partial` Caveat**:
   In real L2 curricula, a deck mixes **structured L1-interference clusters** (e.g., 8 light-verb/preposition pairs) with **independent opaque/arbitrary chunks** (e.g., 16 unrelated idioms). Project #1 observed `FPR = 0.0550` (`> 0.01`) on the 16 flat items due to Rank-1 row-centering coupling and finite-sample eigenvector noise leakage. `L2-C3` mandates testing **two zero-oracle countermeasures** in Sprint-2:
   - **(a) Iterative block-masked centering**: Estimate the Rank-1 fatigue mean using a trimmed median / Huber mean across items instead of the raw arithmetic mean (reduces coupling from one active cluster into flat items).
   - **(b) Loading-sparsity + conservative `SE_safe` floor**: Test `SE_safe = s * max(c_floor, eb_factor)` across `c_floor in {0.50, 0.65, 0.80}` combined with Benjamini-Yekutieli (BY) dependence-robust FDR control ($q = 0.01$, replacing BH when residual cross-block correlation is present).

### 3.3 Kill Criteria (`KC-L2-C3`)
- **`IID 0%` & `L2-Flat-Null` negative controls**: `0.0%` false drift triggers and `FPR <= 0.005` (target `0.0000`).
- **Minority-L1 cohorts (`20%` shift, $N_{\text{eff}} \approx 20$, `S=15` warm-start)**: `F1 >= 0.92`, `FPR <= 0.005` (with `10%` stress shift reported honestly).
- **`L2-Hybrid-Partial` (8 interference items + 16 independent opaque idioms)**: Sprint-2 fix must drive the 16 flat-item **`FPR <= 0.01`** (down from Project #1's `0.0550`) without dropping structured-cluster recall below `0.85`; if BY-FDR / trimmed centering fails to achieve `FPR <= 0.01`, `L2-C3` is restricted to **pre-tagged structured collocation sub-decks only**.

---

## 4. `L2-C4`: 365-Day B1→C1 Plateau Breakthrough via Productivity-Gated Collocation-Seed Renormalization

### 4.1 Four-Way Hard Compression Gate
Over a 365-day B1→C1 trajectory (expanding to $N = 1{,}000$–$5{,}000$ chunks), atomic per-chunk review creates an unsustainable $O(N)$ daily burden. `L2-C4` compresses a family $\mathcal{C}$ of $m \in [4, 7]$ collocations sharing a productive syntactic/lexical frame (e.g., `make + {a decision, progress, an effort, a mistake, room}`) into a single 15 s **generative frame seed** *only* when **all four gates hold**:
1. **Productive maturity**: Minimum member cortical/productive maturity $C_{\text{prod}, i} \ge 0.70$ and stability $S_i \ge 22\text{ d}$.
2. **Slot-substitution transfer invariance (`L2-02` anti-rigidity check)**: Zero-shot unseen-filler slot production $\hat{I}_{\text{slot}}(\mathcal{C}) \ge 0.75$ (verifying generative frame control rather than rote sentence memorization).
3. **Compositional transparency gate**: `is_transparent_frame(C) == True`. **Opaque idioms (`spill the beans`, `bite the bullet`), semi-opaque phrasal verbs with unpredictable particle shifts (`put up with`), and L1-calque traps are strictly quarantined from compression** and remain in atomic `NMPH` / gated-`ASP` queues!
4. **Calque-free gate**: Recent unassisted error log shows L1-calque error rate $< 0.05$ across members of $\mathcal{C}$.

### 4.2 Maintenance & Hysteresis Decompression
- During compressed maintenance, each seed review prompts **timed production of 1–2 randomly rotated slot fillers (including 1 unseen or low-frequency filler)** with immediate corrective feedback. Successful production refreshes coupled family members with realistic **noisy coupling** (e.g., $p_{\text{couple}} = 0.85$, never deterministic `1.0`).
- **Safety valve**: Seed failure, a calque slip on any filler, or a hidden member spot-check miss (`15%` audit rate) **unconditionally decompresses** $\mathcal{C}$ back to $m$ atomic items until all members recover $S_{\min} \ge 28\text{ d}$ and calque rate returns to `0`.

### 4.3 Kill Criteria (`KC-L2-C4`)
- Under `M=15`, 365-day longitudinal simulation including a **14-day vacation gap**, **noisy coupling (`0.85`)**, and **imperfect transparency classification (`FP_rate in {0.05, 0.15}` misclassifying opaque idioms as transparent)**:
  - Reject if annual maintenance hours saved vs atomic `FSRS-6` is **`< 25%`**, **OR** if opaque-idiom Day-365 unassisted `R_prod` drops by **`> 3.0 pp`** relative to atomic `FSRS-6` (silent idiom erosion), **OR** if Day-365 `Calque_Err` rises by **`> +1.5 pp`**.

---

## 5. Falsifiable Sprint-2 Experimental Protocol (Executable Spec for Simulation)

| Module | Proposed Script & Output | Cohorts / Sweep Grid (`M=15` unless noted) | Baselines & Mandatory Negative Controls | Primary Metrics |
| :--- | :--- | :--- | :--- | :--- |
| **`L2-C1`** | `code/experiments/run_l2_c1_c4_365d.py` → `data/frontier__l2_c1_c4_365d.json` | 365 d, `N=360` (`216` transparent collocations + `72` semi-opaque phrasal verbs + `72` opaque idioms), 14-day gap (Days 180–193); `normal` & `adversarial_lazy_translator` (`lazy_copy_prob=0.50`) | `Standard-AI-Translator` ($u=0.90$), `Isolated-Word-FSRS6` ($u=0.0$), `Static-Chunk-FSRS6`; ablation: oracle vs noisy $\hat{s}_{\text{prod}}$, discontinuous dropout shock | `D365 R_rec`, `R_prod`, `Xfer`, `Calque_Err`, `hours/yr`, `offload_events`, `dropouts` |
| **`L2-C2`** | Included in `run_l2_c1_c4_365d.py` | `N=10,000` candidates/setting; `p_sem=0.08`, `p_calque=0.16`, `rho_retry=0.25`, `K_max=3`; sweep $\rho_{\text{tet}} \in \{0.0, 0.25, 0.35, 0.50, 0.70, 0.90, 1.0\}$ | Single neural verifier $V_1$-only, duplicate verifier ($\rho_{\text{tet}}=1.00$), random verifier (`0.50/0.50`), unverified LLM baseline | `escaped_sem` & `escaped_calque` (overall **and** conditional), `abstention_pct`, `gen/v1/v2` calls, `cost_units` |
| **`L2-C3`** | Included in `run_l2_c1_c4_365d.py` | `M=15`, `N_u=100`, `n=24` (`M=276` pairs); Mandarin/Spanish/Japanese L1 shift sweeps `0%, 10%, 20%, 40%, 48%`; compare BH-FDR vs BY-FDR + trimmed centering + `c_floor in {0.50, 0.65, 0.80}` | Unweighted `tau=0.032`, `L2-Flat-Null` (`0` clusters + fatigue), **`L2-Hybrid-Partial`** (8 interference items + 16 independent opaque idioms) | `cold F1`, `warm minority S=15 F1`, `drift_trigger_rate`, `flat_16_FPR`, `r_eff`, `floor_active_rate` |
| **`L2-C4`** | Included in `run_l2_c1_c4_365d.py` | 365 d, `M=15`, 14-day gap, noisy coupling `0.85`; imperfect transparency gate `FP in {0%, 5%, 15%}` with vs without `15%` hidden spot-checks | Atomic `FSRS-6`, ungated blind compression (must collapse opaque idioms!), `L2-C4` w/ four-way gate + hysteresis decompression | `hours_saved_pct`, `transparent R_prod`, `opaque R_prod`, `Calque_Err`, `decompressions`, `spot_catches` |

---

## 6. Known Limitations & Open Risks Before Implementation

1. **Synthetic vs. Real L2 Human Data**: All thresholds (`delta_m = 0.35`, `theta_0/theta_1`, `TPR_1/TPR_2`, `p_calque`) require empirical calibration against real learner logs (e.g., learner-error corpora and corpus-attested collocation benchmarks such as EF-EFCAMDAT / Lang-8 / BNC-COCA PMI tables) once accessed in subsequent sprints.
2. **Corpus Coverage Bias in `L2-C2` $V_2$**: Strict frequency/PMI attestation may falsely reject *newly coined* or domain-specific technical collocations (raising `FPR_2` and abstention rate). Domain-adaptive allowlists are needed for specialized registers (e.g., medical or legal L2).
3. **Symmetric Minority-L1 Cold-Start**: Identical to Project #1's `50/50` symmetry boundary, zero-session cold-start learners from two equally sized L1 cohorts cannot be separated without either a self-declared L1 tag or $S \ge 10$–$15$ warm-start trials.
4. **Semi-Opaque Phrasal Verbs in `L2-C4`**: Polysemous phrasal verbs (`take off`, `make up`) lie between transparent collocations and opaque idioms; Sprint-2 must verify whether placing them in the quarantined bucket vs a separate polysemy-aware frame avoids silent sense-confusion errors.
