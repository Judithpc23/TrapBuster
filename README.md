# TrapBuster

**Beyond Helpfulness Votes: Thematic Content & Trust in Amazon Reviews**

Final project for **Web & Data Science - Politecnico di Milano (2026/27)**.
**Team 3:** Carlotta Amelie Streiber, Judith Isabel Perez Conde · **Final presentation:** 17 December 2026

## Idea

Instead of heavy black-box graph models, we score **what each review talks about** and combine it with Amazon's contextual metadata, to analyse (i) review helpfulness and (ii) fake-review patterns. The approach builds on Erlebach et al. (2025), *Beyond helpfulness votes: Examining the helpfulness of content in online customer review text*, Decision Support Systems 200, 114502.

1. **8-number content profile (LLM, structured JSON output):** each review is split into clauses; we count positive and negative mentions in four themes - *Product*, *Customer*, *Purchase*, *Seller*.
2. **Contextual metadata:** star rating, `verified_purchase`, `helpful_vote`, images, timing, reviewer activity.
3. **Interpretable analysis:** statistical comparisons, LightGBM and SHAP.

## Research questions

- **Q1 - Content vs. context in helpfulness.** On Amazon Reviews 2023, do Product and Customer-fit clauses or contextual factors (timing, verified purchase, photos) better explain `helpful_vote`?
- **Q2 - Fake vs. real signatures.** Do fake reviews (including AI-generated ones) show generic Product-positive praise, little personal Customer detail and weak contextual trust signals?
- **Q3 - 2022 vs. 2023 shift.** Did "helpful-sounding" themes increase after the ChatGPT launch (30 Nov 2022), even when contextual trust signals look suspicious? *(Descriptive comparison; not a causal design.)*

## Status

| Step | State |
|---|---|
| Amazon Reviews 2023 sample cleaned and profiled (`notebooks/01_amazon_reviews_eda.ipynb`) | Done |
| Labelled fake set: `modern-fake-reviews`, `CG` half (16,172 reviews) | Done |
| LLM clause extraction (Qwen2.5-3B-Instruct): 35,000 Amazon reviews and 16,172 fake reviews | Done |
| Analysis notebooks for Q1, Q2 and Q3, reproducible from a fresh clone | Done |
| Results: figures, tables and one report per question ([`results/`](results/)) | Done |
| Technical report ([`docs/team3_technical_report.md`](docs/team3_technical_report.md)) | Done |

### Notebooks

| Notebook | What it does |
|---|---|
| `01_amazon_reviews_eda` | Cleaning, features and descriptive analysis of the Amazon sample |
| `02a_llm_content_extraction_amazon_reviews` | 8-number content profile for the 35,000-review sample (3 parts) |
| `02b_llm_content_extraction_fake_reviews` | Same profile for the 16,172 fake reviews |
| `AnalysisQ1` | Content vs. context: OLS with controls, LightGBM + SHAP |
| `AnalysisQ2` | Fake vs. real: hypothesis tests, logistic regression, classification |
| `AnalysisQ3` | 2022 vs. 2023: interrupted time series, difference-in-differences |

### Samples
- **Working sample (EDA):** 694,253 reviews · 631,986 reviewers · 112,565 products (`parent_asin`); timestamps from 2000-11 to **2023-09-09** (2023 is incomplete); 90.5% verified purchases; only 6.81% of reviewers have more than one review in the sample.
- **Classified sample:** 35,000 reviews, 5,000 per year from 2017 to 2023.
- **Fake set:** 16,172 machine-generated (`CG`) reviews from *modern-fake-reviews* (Flowerly, Hugging Face, CC-BY-4.0). The real reference for Q2 is Amazon reviews up to 2022, assumed genuine.

Column dictionary: [`docs/data_dictionary.md`](docs/data_dictionary.md). Files, sources and how to reproduce: [`data/README.md`](data/README.md).

## Repository structure

```text
TrapBuster/
├── data/                  Input datasets (see data/README.md)
├── docs/                  Technical report and data dictionary
├── notebooks/             EDA, LLM extraction, analysis of Q1-Q3, shared plot style
├── results/               Final outputs
│   ├── Q1/                  README.md (report) · figures/ (12) · data/ (7 CSV)
│   ├── Q2/                  README.md (report) · figures/ (16) · data/ (5 CSV)
│   └── Q3/                  README.md (report) · figures/ (2)  · data/ (6 CSV)
├── scripts/               Builds the small timing lookup from the raw features file
└── requirements.txt       Pinned dependencies
```

**Looking only for the results?** Nothing needs to be run: start at [Q1](results/Q1/README.md), [Q2](results/Q2/README.md) or [Q3](results/Q3/README.md).

## How to reproduce the results

All inputs for the three analysis notebooks are in the repository. No GPU, API key or extra download is needed. A full run takes about 3 minutes. Tested with Python 3.14.4.

### 1. Clone the repository

```bash
git clone https://github.com/Judithpc23/TrapBuster.git
cd TrapBuster
```

### 2. Create a virtual environment and install the dependencies

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS, LightGBM also needs OpenMP: `brew install libomp`.

### 3. Run the notebooks, in this order

Open each notebook in VS Code or Jupyter, select the `.venv` kernel and choose **Run All**. Q1 must run first, because it builds a file that Q2 and Q3 read.

| Order | Notebook | Reads | Approx. time | Compare with |
|:-:|---|---|:-:|---|
| 1 | `notebooks/AnalysisQ1.ipynb` | `amazon_merged_final.csv`, `amazon_timing_lookup.csv` | 80 s | [`results/Q1/`](results/Q1/) |
| 2 | `notebooks/AnalysisQ2.ipynb` | Q1 output, `train_fake_classified.csv`, `amazon_timing_lookup.csv` | 40 s | [`results/Q2/`](results/Q2/) |
| 3 | `notebooks/AnalysisQ3.ipynb` | Q1 output | 20 s | [`results/Q3/`](results/Q3/) |

### 4. Check the output

The notebooks show every figure inline and write their figures and tables to `data/`. They should match the reference files in `results/`. Random seeds are fixed; small numerical differences are still possible on a different OS, CPU or package version.

### Scope

This reproduces everything from the LLM-classified data to the results. The upstream notebooks are included to document how that data was made, but they are not one-click reproducible: `01` needs the raw Amazon file, and `02a`/`02b` need a GPU on Colab and some intermediate files that are not in the repository. `amazon_timing_lookup.csv` was extracted from a 290 MB file with `scripts/make_timing_lookup.py`; you do not need to run that script.

## Methodological safeguards

- **User-grouped cross-validation** (no reviewer in both training and test folds) and a 2023 hold-out period for Q1.
- **Effect sizes and confidence intervals**, not only p-values; Holm correction for the Q2 tests.
- **Counts over the whole sample:** `user_review_count` and the product counts use the whole sample and include later reviews, so they are treated as descriptors of exposure, not as information available at posting time.
- **Labels are proxies.** A verified-purchase flag, an unverified review or an AI-generated text is not proof of fraud; `CG` marks machine authorship, not deceptive intent.
- **Associations, not causal effects.** The 2022 vs. 2023 comparison is descriptive.

## Deliverables (course requirements)
- Technical Report (6–8 pages) — Explain your research question, data sources, methods, results, evaluation, and limitations. It should also contain the link to the public GitHub repository.
Filename: team#_technical_report.pdf

- AI-Use and Error-Analysis Document — Describe how you used AI tools, how you verified their outputs, and any errors or limitations identified.
Filename: team#_AI_use_error_analysis.pdf

- Presentation Slides — Submit the slides used for your final project presentation, summarising your research question, methodology, key findings, results, and conclusions.
Filename: team#_presentation_slides.pdf

*The number of your team: 3*

Important: All submitted files must be in PDF format and follow the specified naming convention. Ensure that all links are accessible and working before submission.

- final presentation (17 Dec, 6 min + 3 min Q&A) · optional interactive website. Upload deadline: 16 Dec 2026, 16:00.

## Initial exploration (superseded)

The first plan (a web "Review Analyzer" and text vs. behaviour fusion models) and the five datasets downloaded for initial inspection (`op_spam_v1.4`, `yelp_dataset`, `fake-reviews-dataset.csv`, `gmr-pl-fake-reviews-dataset`, `modern-fake-reviews`) are kept for reference; the original proposal and SRS remain in the [`docs` branch](https://github.com/Judithpc23/TrapBuster/tree/docs). Raw files: [TrapBuster datasets folder (Google Drive)](https://drive.google.com/drive/folders/1oEAx7Iw3aLtEmP27YmrEcFj58apokJDy?usp=sharing).

## License and datasets

A code license has **not yet been chosen**. The Amazon files committed in `data/` contain review text and are included only to reproduce this course project. Amazon Reviews 2023: Hou et al. (2024), arXiv:2403.03952. `modern-fake-reviews`: Flowerly, CC-BY-4.0.
