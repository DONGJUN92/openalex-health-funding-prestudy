# 2026 KMIS Spring Joint Conference Best Paper — English Methodological Summary

- **Title (Translated from Korean):** *Changes in Trust Signals on Open-Source Development Platforms in the Generative AI Era: A Survival Analysis of GitHub Projects*
- **Original Korean Title:** 생성형 AI 시대 오픈소스 개발 플랫폼의 신뢰 신호 변화: GitHub 프로젝트 생존성 분석
- **Authors:** Dongjun Shin (M.S. Candidate, School of Business and Technology Management, KAIST; `holiymusic@kaist.ac.kr`) & Hangjung Zo (Professor, School of Business and Technology Management, KAIST)
- **Recognition:** **Best Paper Award**, 2026 Spring Joint Conference of the Korea Society of Management Information Systems (KMIS) & affiliated societies (June 5, 2026)

---

## 1. Research Problem & Theoretical Framework

Drawing on **Signaling Theory** (Spence, 1973; Connelly et al., 2011), this study investigates how the rapid diffusion of generative AI alters the informational value of observable project signals in open-source software ecosystems. Generative AI sharply lowers the production and faking cost of **low-cost documentation signals** (e.g., `README` files), whereas **high-cost behavioral signals** (e.g., formal software releases requiring build integrity, dependency management, and versioning) preserve higher execution costs. We examine whether the association between each signal class and project survival/platform attention diverged asymmetrically before and after generative AI adoption (`post_ai`: December 2022 onward).

---

## 2. Large-Scale Data Pipeline & Quasi-Experimental Design

1. **Multi-Stage Ingestion (BigQuery + 7 GitHub REST API Endpoints):**
   - Constructed a 2021–2024 repository birth registry via BigQuery `CreateEvent` and `PullRequestEvent` language inference.
   - Collected full repository metadata across **295,920 repositories** (221,940 Python; 73,980 Rust) via the GitHub REST API, plus 14 collaboration metrics across 7 additional endpoints.
2. **Propensity Score Matching (PSM):**
   - Applied 1:1 nearest-neighbor logit matching without replacement (`caliper = 0.2 × SD`), yielding a balanced **137,540-repository cohort** (68,770 per group) with strict covariate balance (**max |SMD| = 0.0295**, mean |SMD| = 0.0127, 0 duplicates, ESS ratio = 1.0).
3. **Econometric Estimation & Robustness Checks:**
   - Estimated **fixed-horizon survival** (`survive_6m`, `survive_12m` — eliminating cohort age confounding), abandonment (`Event`), and platform attention (`log(1 + stars)`) using OLS and Linear Probability Models (LPM) with **HC1 heteroskedasticity-robust standard errors**.
   - Validated findings via annual/monthly **Event Studies** (2021 baseline), ecosystem heterogeneity splits, **README byte-threshold sensitivity grids** (200 / 400 / 800 / 1,200 bytes), winsorization, and alternative cutoff dates (January 2023).

---

## 3. Core Empirical Findings

- **Asymmetric Signal Shift Post-AI:**
  - Low-cost documentation signals (`readme × post_ai`) weakened significantly for both platform attention (**−0.0145\*\*\***) and 12-month survival (**−0.0030\*\***), alongside rising README ubiquity (400B+ share: `51.88%` in 2021 → `57.80%` in 2024).
  - High-cost behavioral signals (`release × post_ai`) remained stable or strengthened significantly for 6-month survival (**+0.0546\*\*\***) and 12-month survival (**+0.0299\*\*\***), while release scarcity held flat (`16.52%–18.17%`).
- **Gradual Structural Diffusion:** Annual Event Study estimates confirmed a progressive trend (README marginal effect on stars: `0.0621` in 2021 → `0.0444` in 2024; release marginal effect: `0.2754` → `0.3269`), while fixed-horizon 12-month survival fell from `52.55%` (2021) to `30.20%` (2024).
- **Transparent Identification Discipline:** The study explicitly distinguishes observational correlation from causal identification and documents sensitivity across thresholds and cutoffs.

---

## 4. Methodological Relevance to the OpenAlex Health Funding Landscape Project

This study demonstrates direct readiness for million-record open bibliometric infrastructure research:
- **Multi-Endpoint REST API ETL at Scale** (hundreds of thousands of entities) → transfers directly to OpenAlex `/awards`, `/funders`, and `/works`.
- **Fixed-Horizon Cohort & Threshold Sensitivity Design** → transfers directly to locking a clean 2015–2024 baseline (isolating 2025–2026 ingestion lag) and auditing OpenAlex topic-score thresholds ($\tau \in \{0.05, 0.15, 0.25\}$).
- **Signal Distortion & Calibration Lens** → directly informs our dual-track calibration separating metadata visibility artifacts from substantive health-research funding inequities.
