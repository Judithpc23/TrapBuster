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
| Labeled Fake/Real sample (~4,000 reviews) | **Open - source not fixed** |
| LLM clause extraction (8 theme columns) | Not started |
| Modelling (LightGBM + SHAP), error analysis | Not started |
| Report, AI-use document, slides | In progress |

### Working sample (verified from the processed file)
- 694,253 reviews · 631,986 reviewers · 112,565 products (`parent_asin`)
- Review timestamps from 2000-11 to **2023-09-09** (2023 is incomplete)
- 90.5% verified purchases · only 6.81% of reviewers have more than one review in the sample (so reviewer-history features are weak here)

Column dictionary: [`docs/data_dictionary.md`](docs/data_dictionary.md). Data access and reproduction: [`data/README.md`](data/README.md).

## Methodological safeguards

- **User-grouped train/test splits** (no reviewer in both sets).
- **No temporal leakage:** `user_review_count` and the product counts in the processed table use the whole sample; recompute them from earlier reviews before modelling.
- **Labels are proxies.** A verified-purchase flag, an unverified review or an AI-generated text is not proof of fraud; AI authorship is not the same as fake. Label provenance will be documented per dataset.
- Report PR-AUC / F1 with bootstrap confidence intervals; inspect 40-50 error cases manually; manually validate 50 LLM extractions.

## Open decisions

1. **Source of the labeled Fake/Real set** (must expose the metadata needed by Q2, e.g. `verified_purchase`, timing).
2. **Extraction LLM** (API such as Gemini Flash vs. open-weights such as Qwen).
3. Final split of work between data/extraction and modelling/analysis.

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

A code license and a dataset redistribution policy have **not yet been chosen**. Do not upload restricted or copyrighted data. Amazon Reviews 2023: Hou et al. (2024), arXiv:2403.03952.
