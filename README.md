# OpenAlex Health Research Funding Landscape — Live API Pre-Study & QA Audit

[![OpenAlex REST API](https://img.shields.io/badge/OpenAlex_API-Live_Snapshot_2026--12--30-2563eb)](https://docs.openalex.org/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B_(stdlib_only)-16a34a)](https://www.python.org/)
[![Code License: MIT](https://img.shields.io/badge/Code_License-MIT-0f172a)](./LICENSE)
[![Data & Figures: CC BY 4.0](https://img.shields.io/badge/Data_%26_Figures-CC_BY_4.0-d97706)](https://creativecommons.org/licenses/by/4.0/)

This repository provides reproducible empirical pre-study scripts, verified API summary outputs, a **2-page Visual Proposal Companion PDF** ([`Proposal_Companion_Visual_Brief.pdf`](./Proposal_Companion_Visual_Brief.pdf)), and a concrete metadata quality audit accompanying **Dongjun Shin's** research proposal—***The Open Global Health Research Funding Landscape (2015–2024): A Validated, Repeatable Framework for Interdisciplinary Boundaries, Burden Alignment, and Structural Equity***—submitted to the **OpenAlex Call for Proposals**.

> **Quick Links:**
> - **2-Page Visual Proposal Companion (PDF):** [`Proposal_Companion_Visual_Brief.pdf`](./Proposal_Companion_Visual_Brief.pdf)
> - **Prior Large-Scale API Research Summary (2026 KMIS Best Paper):** [`docs/KMIS_2026_Best_Paper_Summary.md`](./docs/KMIS_2026_Best_Paper_Summary.md)

Prior to designing the proposal's methodology, we profiled the live OpenAlex REST API across `/awards` (**15,681,127** grants), `/funders` (**39,586** organizations), and `/works` (**301,809,644** outputs; **72,205,401** health works) at snapshot UTC `2026-12-30T07:08` (total API query cost: **~$0.01 USD**). Our audit demonstrates both the transformative scale of OpenAlex's open funding graph and the exact structural artifacts that must be resolved—in live co-design with the OpenAlex engineering team—to build a decision-grade global benchmark post-Viergever & Hendriks (2016).

---

## Key Empirical Findings Summary

All metrics below are directly reproducible offline from [`data/openalex_funding_prestudy.json`](./data/openalex_funding_prestudy.json) and [`data/openalex_deep_verification.json`](./data/openalex_deep_verification.json) via `python scripts/summarize_prestudy.py`.

| Audit Dimension | Live OpenAlex Metric (UTC `2026-12-30T07:08`) | Empirical Value | Methodological & Co-Design Implication |
|---|---|---:|---|
| **Global Graph Scale** | Total `/awards` indexed (`G*` entities, 41 fields) | **15,681,127** | Spans **39,586** `/funders` (29,958 with `awards_count > 0`) and **301,809,644** `/works` (**72,205,401** in Health Sciences). |
| **The "Invisible Half" (Topic Missingness)** | Awards missing award-level topics (`topics.id:null`) | **8,603,493 (54.87%)** | Includes **100%** of `crossref_work_funders` (6.70M), `europepmc_work_funders` (880.5K), and `crossref_work.grants` (271.9K). |
| **Recoverable Output Linkage** | Topic-less awards with `funded_outputs_count > 0` | **7,369,985 (85.66%)** | **85.66%** of topic-less grants already link to classified works, enabling bottom-up topic propagation (**Track B**). |
| **Non-Western & Major Funder Drop-Out** | Funder-level `topics.id:null` rate under naive topic filters | **NRF Korea 100.0%**<br>**ICMR India 87.6%**<br>**NSFC China 80.5%** | Naive `topics.domain.id:4` queries erase Korea NRF (118,300/118,300), India ICMR (9,432/10,773), China NSFC (950,130/1,180,478), European Commission (**39.6%**, 37,203/93,966), and Wellcome Trust (**38.2%**, 16,368/42,854). |
| **Interdisciplinary Health Boundary** | Health awards (`topics.domain.id:4`) with primary topic outside Health Sciences (`primary_topic.domain.id:!4`) | **768,382 / 2,153,000 (35.69%)** | Exact reproduction of the CFP's ~35% boundary figure (Life Sciences 61.98%, Social Sciences 22.63%, Physical Sciences 15.39%), plus **459,477** SDG 3 grants and **947,585** foundational biomedical grants outside Domain 4. |
| **Monetary Missingness & Portal Cliffs** | All `/awards` missing `amount` (`null`) vs. `amount > 0` | **59.57% missing** (9,341,662)<br>**39.98% `> 0`** (6,268,890) | Among `topics.domain.id:4` grants, `amount > 0` is **77.78%** (1,674,532) due to exclusion of work-derived grants, yet Germany DFG (`gepris`, 26,057) and Brazil FAPESP (`fapesp_bv`, 32,595) have **0.00%** health amounts (Portugal FCT stands at **39.89%**, 6,600/16,547), and `nih_exporter` misses **36.85%**. |
| **FX Conversion Nulls** | Health awards with `amount > 0` but `amount_usd: null` | **19,720** (0.92% health)<br>**119,036** (all awards) | Concentrated in pre-1999 historical grants and **522** future-dated (`start_year: 2027`) European grants (`EUR` 7,486; `AUD` 5,226; `PLN` 3,572). |
| **Sub-Award Double-Counting Risk** | Health awards from `usaspending_subaward` & `has_parent_award: true` | **77,235** (`usaspending_subaward`)<br>**235,802 (10.95%)** (`has_parent`) | Unfiltered summation double-counts prime awards (e.g., NIH `nih_exporter`) alongside pass-through sub-awards (`44,558` umbrella awards have `sub_awards_count > 0`). |
| **Non-Research Grant Contamination** | Health awards flagged `research_scope.is_research: false` | **111,656 (5.19%)** (health)<br>**574,736 (3.67%)** (all) | Driven by non-research training, clinical service, and sports/mobility grants in NIH (33,135), HRSA (23,550), USDA (20,438), CDC (13,623), and Erasmus+ (8,646). |
| **Geographic Field Desynchronization** | Health awards with `institution_awarded` country present but `has_recipient_country: false` | **1,661,478 (77.17%)** | `institution_awarded.country_code` covers **80.32%** (1,729,202) of health grants, whereas `has_recipient_country: true` covers only **5.82%** (125,252 across 16 provenances); **57,528 (2.67%)** have only `recipient_countries`. |
| **Africa Visibility Collapse & Divergence** | Africa share in health `/works` vs. `institution_awarded` vs. `recipient_countries` | **2.97%** (`/works`, 1.39M)<br>**0.48%** (`inst_awarded`, 8,266)<br>**6.15%** (`recipient_countries`, 7,967) | **6.2x visibility collapse** from African health research output to prime awardee metadata, and a **12.8x divergence** between OpenAlex's two geographic fields. |
| **Ingestion Lag & Cohort Cutoff** | Health awards by `start_year`: 2020 peak -> 2024 -> 2025 -> 2026 | **90,297** (2020) -> **80,752** (2024) -> **68,547** (-15.1%) -> **54,472** (-20.5%) | Sharp 2025–2026 drop reflects portal reporting lag; locks core baseline at **2015–2024** while isolating audited low-lag sentinel funders for 2025–2026 monitoring. |

---

## Visual Highlights

### 1. Defining the 35.69% Interdisciplinary Health Boundary
![3-Tier Interdisciplinary Health Boundary](figures/fig1_health_boundary.png)
*Out of 2,153,000 awards tagged with Health Sciences (`topics.domain.id:4`), 768,382 (35.69%) carry primary topics in Life, Social, or Physical Sciences—capturing flagship HIV, Alzheimer's, longitudinal cohort, surgical engineering, and medical AI investments that naive single-domain filters discard.*

### 2. Recovering the "Invisible Half" of Global Health Funding
![Invisible Half and Output-Linked Topic Recovery](figures/fig2_invisible_half_recovery.png)
*While 54.87% (8.60M) of OpenAlex awards lack direct grant-level topics—erasing 80–100% of major non-Western national funders such as Korea's NRF, India's ICMR, and China's NSFC—85.66% (7.37M) link directly to classified `funded_outputs`, enabling calibrated portfolio share recovery.*

### 3. Geographic Field Desynchronization & the 6.2x Africa Visibility Gap
![Geographic Metadata Desynchronization and Visibility Gap](figures/fig3_geographic_visibility_gap.png)
*A 77.17% synchronization gap between `institution_awarded` and `recipient_countries` produces a 12.8x divergence in Africa's apparent grant share (0.48% vs. 6.15%) and masks a 6.2x visibility collapse relative to Africa's 2.97% share of global health research outputs.*

### 4. V2 Two-Track Architecture & 3-Sprint OpenAlex Co-Design Loop
![V2 Framework and 3-Sprint Co-Design Roadmap](figures/fig4_co_design_roadmap.png)
*Our 6-month execution blueprint pairs a falsifiable two-track measurement engine (2015–2024 baseline + counterfactual shock & sentinel pulse bridges) with a 3-Sprint Live QA Co-Design Loop synchronized to OpenAlex engineering cycles and the July 2027 Researchfish sunset.*

---

## Concrete Data-Quality Edge Cases Observed

Every issue reported to OpenAlex in **Sprint 1 (QA Issue Pack v1)** is backed by deterministic API filters and verified entity IDs:

| Edge-Case Category | Verified Award ID | Funder & Provenance | Observed Record Artifact in Live API | Proposed V2 / OpenAlex Pipeline Fix |
|---|---|---|---|---|
| **Acknowledgment Parsing Stub** | [`G8682592842`](https://api.openalex.org/awards/G8682592842) | NIH (`europepmc_work_funders`) | `funder_award_id: "Tier 2"`, `display_name: null`, `amount: null`, `topics: []` — generic tier label parsed as a grant ID. | Regex + LLM QA anomaly filter on `funder_award_id` token entropy & boilerplate patterns. |
| **Acknowledgment Parsing Stub** | [`G8968850638`](https://api.openalex.org/awards/G8968850638) | Univ. of Ottawa (`crossref_work_funders`) | `funder_award_id: "Tier 1"`, `display_name: null`, `amount: null` — Canada Research Chair tier text ingested as standalone award. | Stopword/tier-label blocklist during Crossref/Europe PMC grant string normalization. |
| **Future-Dated FX Null** | [`G3464653562`](https://api.openalex.org/awards/G3464653562) | NWO Netherlands (`nwopen`) | *"BioPump - Biodegradable MEMS implants..."* (`start_year: 2027`), `amount: 849,943 EUR`, `amount_usd: null`. | Trailing latest-year FX rate fallback (`amount_usd_basis: "latest_available_rate"`) for `start_year > current_fx_table`. |
| **Future-Dated FX Null** | [`G3868590456`](https://api.openalex.org/awards/G3868590456) | Horizon Europe ERC (`erc`) | *"Topology for understanding the paired nature of cardiac arrhythmia"* (`start_year: 2027`), `amount: 2,000,000 EUR`, `amount_usd: null`. | Apply trailing FX fallback + historical pre-1999 European currency conversion table. |
| **Umbrella / Sub-Award Overlap** | [`G451542874`](https://api.openalex.org/awards/G451542874) | NIH NCRR (`nih_exporter`, `P51RR013986`) | *"The Southwest National Primate Research Center"*, `amount_usd: $81,738,724`, linked to `sub_awards_count: 1,019` child records. | Deduplicate parent/child rollups (`has_parent_award: false`) and isolate `usaspending_subaward` (77,235 health records). |
| **Non-Research Grant in Health** | [`G1046748328`](https://api.openalex.org/awards/G1046748328) | Erasmus+ (`erasmus_plus`) | *"Strengthening Youth Basketball Coaching..."* (`18,430 EUR`), tagged under Health Professions (*Sports & Physical Education*, 0.132) despite `is_research: false`. | Enforce `research_scope.is_research != false` and topic-score threshold grid ($\tau \in \{0.05, 0.15, 0.25\}$). |
| **35.7% Boundary Exclusion (Social Sci.)** | [`G422804853`](https://api.openalex.org/awards/G422804853) | NIH NICHD (`nih_exporter`, `P01HD031921`) | *Add Health* longitudinal cohort (`$114,165,158`, 2,741 outputs); primary topic in Social Sciences (*Health disparities*, 0.895), secondary Health topic (0.033). | 3-Tier hierarchical health boundary + GBD Level-2 / UKCRC HRCS crosswalk with fractional counting. |
| **35.7% Boundary Exclusion (CS / AI)** | [`G4203515147`](https://api.openalex.org/awards/G4203515147) | NIH NIBIB (`nih_exporter`, `U54EB005149`) | *National Alliance for Medical Image Computing (NAMIC)* (`$39,283,649`, 783 outputs); primary topic in Computer Science (*Medical Image Segmentation*, 0.911). | Retain in Tier 3 (Cross-Cutting Health Technology) validated against NIH RCDC ground truth. |
| **35.7% Boundary Exclusion (Engineering)** | [`G742712359`](https://api.openalex.org/awards/G742712359) | Wellcome Trust (`wellcome_trust`, `203145/Z/16/Z`) | *Wellcome Trust Centre for Surgical and Interventional Sciences* (`£6,565,142` / `$8.49M`, 466 outputs); primary topic in Engineering (0.444). | Retain in Tier 3 and benchmark against Wellcome/UKRI public HRCS coding. |
| **35.7% Boundary Exclusion (Env. Sci.)** | [`G3653777572`](https://api.openalex.org/awards/G3653777572) | Wellcome Trust (`wellcome_trust`, `217065/Z/19/Z`) | *Avon Longitudinal Study of Parents and Children (ALSPAC)* (`£4,163,648` / `$5.04M`, 1,615 outputs); primary topic in Environmental Science (0.340). | Retain via multi-topic fractional allocation across Life-Course & Environmental Health categories. |

---

## Repository Structure

```text
openalex-health-funding-prestudy/
├── README.md                              # Executive summary, empirical tables, edge cases, and reproduction guide
├── Proposal_Companion_Visual_Brief.pdf    # 2-page executive Visual Proposal Companion (4 figures + 2 summary tables)
├── LICENSE                                # MIT License (code); CC-BY-4.0 notice for data & figures
├── requirements.txt                       # Zero third-party deps for API scripts; optional matplotlib>=3.8 for charts
├── .gitignore                             # Standard Python & environment ignores
├── docs/
│   └── KMIS_2026_Best_Paper_Summary.md    # English methodological summary of 2026 KMIS Best Paper (295,920-repo study)
├── scripts/
│   ├── explore_openalex_funding.py        # 6-pillar live OpenAlex REST API profiler (/awards, /funders, /works)
│   ├── verify_deep_findings.py            # Deep audit of topic-less awards, recipient_countries, & global funders
│   └── summarize_prestudy.py              # Zero-dependency offline summary table printer from verified JSONs
├── data/
│   ├── openalex_funding_prestudy.json     # Verified 6-pillar API snapshot (UTC 2026-12-30T07:08, ~$0.01 USD)
│   └── openalex_deep_verification.json    # Verified topic-less & global funder benchmark data
└── figures/                               # High-resolution publication figures (300 DPI PNG)
    ├── fig1_health_boundary.png
    ├── fig2_invisible_half_recovery.png
    ├── fig3_geographic_visibility_gap.png
    └── fig4_co_design_roadmap.png
```

---

## Quickstart & Exact Reproduction Commands

### Prerequisites
- **Python 3.10+** — All three audit scripts in `scripts/` use **100% Python standard library modules** (`json`, `os`, `pathlib`, `time`, `urllib`, `datetime`). **Zero third-party packages are required** to inspect the pre-study results or re-query the OpenAlex API.
- *(Optional)* `matplotlib>=3.8` if regenerating custom plots (`pip install -r requirements.txt`).

### 1. Instant Offline Verification (0 seconds, $0 API cost)
Verify script syntax and reproduce every summary statistic directly from the committed JSON snapshots in `data/`:

```bash
python -m py_compile scripts/explore_openalex_funding.py scripts/verify_deep_findings.py scripts/summarize_prestudy.py
python scripts/summarize_prestudy.py
```

### 2. Re-Running Against the Live OpenAlex REST API (~90 seconds, ~$0.01 USD)
To join OpenAlex's polite pool, set `OPENALEX_MAILTO` (or `OPENALEX_EMAIL`) to your contact email for the `User-Agent` header. If using an OpenAlex API key, set `OPENALEX_API_KEY`:

```bash
# Linux / macOS
export OPENALEX_MAILTO="your.email@institution.edu"
# Optional: export OPENALEX_API_KEY="your_openalex_api_key"

# Windows PowerShell
$env:OPENALEX_MAILTO="your.email@institution.edu"
# Optional: $env:OPENALEX_API_KEY="your_openalex_api_key"

python scripts/explore_openalex_funding.py
python scripts/verify_deep_findings.py
python scripts/summarize_prestudy.py
```

---

## Methodology Preview (V2 Framework)

Our 6-month study (*February–August 2027*) operationalizes these pre-study findings into an auditable, annually repeatable open pipeline:

1. **Standardized Spine & 3-Tier Boundary Sensitivity (RQ1):** Locks a **2015–2024** 10-year cohort (preventing 2025–2026 ingestion-lag distortion), filters `research_scope.is_research != false`, applies fractional counting, and maps all 4,516 OpenAlex Topics deterministically to **IHME GBD Level-2 (~22 disease groups) + Foundational/Cross-Cutting Health Systems** and **UKCRC HRCS Health Categories (21)**. Classification accuracy and threshold sensitivity ($\tau \in \{0.05, 0.15, 0.25\}$) are audited against **NIH RCDC**, **Wellcome/UKRI HRCS** ground-truth labels, and a **1,000-grant stratified human audit** (Cohen's $\kappa$).
2. **Calibrated Two-Track Global Coverage & Open AI (RQ2):** Combines **Track A** (ROR hierarchy roll-ups for NIH's 27+ ICs, parent/sub-award deduplication, trailing FX fallback, constant-USD CPI/PPP) with **Track B** (topic propagation across 7.37M output-linked grants including Europe PMC/DataCite preprints, datasets, and software using a 3-year fixed output window and fractional paper-funding credit). Rather than biased HIC-to-LMIC dollar imputation, Track B estimates **within-funder disease portfolio shares ($\sum_d s_{f,d} = 1$) and Revealed Comparative Advantage (RCA)**, validated via stratified **Leave-One-Funder-Out Cross-Validation (LOFO-CV)** and **Mask-and-Recover** testing, supplemented by frozen open-weight embeddings (`BGE-M3` + `PubMedBERT`) on ambiguous boundary records.
3. **Structural Equity, Local DALY Alignment & Shock Fragility (RQ3):** Tests whether LMIC-led prime awards (`institution_awarded` in LMIC) align significantly better with **Local/Regional DALYs** than HIC-routed awards; maps a **3-Stage Visibility Retention Funnel** across Brazil, Korea, India, and Africa; and bridges to 2025–2027 policy urgency via **Counterfactual Donor Contraction Stress-Tests (-25% / -50%)** and an audited **Low-Lag Sentinel Funder Pulse (2025–2026)**.
4. **3-Sprint Live QA Co-Design with OpenAlex:** Delivers **Sprint 1 QA Issue Pack v1** (Months 1–2), **Sprint 2 Before/After Infrastructure Improvement Scorecard** (Months 3–4), and **Sprint 3 1-Click Open Pipeline, Executive Policy Brief, Quarto Self-Service Funder Benchmarking Pack, and 2028 Metadata Roadmap** (Months 5–6, timed immediately after the July 31, 2027 Researchfish sunset).

---

## License

- **Source Code (`scripts/`):** Released under the [MIT License](./LICENSE) (Copyright © 2026 Dongjun Shin).
- **Pre-Study Data & Figures (`data/`, `figures/`):** Released under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/), derived from [OpenAlex](https://openalex.org/) (CC0 public domain metadata).

---

## Contact

**Dongjun Shin** · M.S. Researcher, School of Business and Technology Management, KAIST  
Email: [holiymusic@kaist.ac.kr](mailto:holiymusic@kaist.ac.kr)
