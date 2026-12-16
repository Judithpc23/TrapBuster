# Q1: Do content or context features better explain helpful votes?

Source notebook: [AnalysisQ1.ipynb](../../notebooks/AnalysisQ1.ipynb)

## Main result

**Context explains far more than LLM-extracted content.**

| Evidence | Context only | Content only | Both |
|---|---:|---:|---:|
| ROC-AUC (5-fold CV, 2017–2022) | 0.724 | 0.649 | 0.721 |
| PR-AUC (5-fold CV, 2017–2022) | 0.497 | 0.386 | 0.493 |
| OLS R² (with year fixed effects) | 0.128 | 0.055 | 0.131 |

Adding content to context raises R² by only 0.003, while adding context to content raises it by 0.075. Review length, timing and exposure, photos and verified purchase are the main signals.

## How the results were obtained

### Input data

- `data/amazon_merged_final.csv`: 35,000 reviews (5,000 per year, 2017–2023) with the 8 LLM theme counts.
- `data/amazon_timing_lookup.csv`: each sampled product's first review date and the data cutoff, extracted from the full processed sample (see `data/README.md`).

### Steps

1. **Prepare the data.** Compute days since the product's first review and review age, derive content features (clause totals, theme shares, mixed sentiment) and save `amazon_q1_ready.parquet`. Q2 and Q3 use this file too.
2. **Split by time.** Use 2017–2022 (30,000 reviews) for the analysis and hold out 2023 (5,000 reviews) for a temporal check.
3. **Explore one feature at a time.** Spearman correlations and Mann–Whitney tests against helpful votes (figures 01 and 03).
4. **Compare feature sets.** Train LightGBM on context only, content only and both, with 5-fold cross-validation grouped by reviewer so the same person is never in both train and validation (figure 02).
5. **Explain the combined model.** Compute out-of-fold SHAP values to rank features and inspect interactions (figures 04 and 05). This step uses the combined feature set without clause density.
6. **Check stability in 2023.** Apply the 2017–2022 model to 2023 and compare feature importance with a model trained on 2023 (figure 06).
7. **Control for confounders.** Fit OLS on log(1 + helpful votes) with standardized predictors, year fixed effects and standard errors clustered by reviewer (figure 07).
8. **Separate exposure from other context.** Regroup the SHAP importances into content, exposure / review age, and other context (figure 08).
9. **Summarize the answer.** Plot ROC-AUC, PR-AUC, incremental R² and the Bonferroni-adjusted coefficients (figures 09 to 12).

### How to run it

Tested with Python 3.14.4; package versions are pinned in `requirements.txt`. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Open the notebook from the `notebooks/` folder (paths are relative to it) and choose **Run All**. The notebook writes its figures and tables to `data/`; `figures/` contains copies of those figures with descriptive names and `data/` contains copies of the result tables.

## Result tables

| File | Contents |
|---|---|
| [q1_step2_eda_2017_2022.csv](data/q1_step2_eda_2017_2022.csv) | Per-feature means, Spearman correlations and Mann–Whitney p-values |
| [q1_step3_ablation_2017_2022.csv](data/q1_step3_ablation_2017_2022.csv) | Cross-validated performance of context, content and combined models |
| [q1_step4_shap_importance_2017_2022.csv](data/q1_step4_shap_importance_2017_2022.csv) | SHAP importance per feature, 2017–2022 |
| [q1_step5_shap_shift_2023.csv](data/q1_step5_shap_shift_2023.csv) | SHAP importance shares, 2017–2022 vs. 2023 |
| [q1_step6_ols_coefficients.csv](data/q1_step6_ols_coefficients.csv) | OLS coefficients, confidence intervals and adjusted p-values |
| [q1_step6_ols_r2.csv](data/q1_step6_ols_r2.csv) | R² of the content, context and full OLS models |
| [q1_step7_shap_three_groups.csv](data/q1_step7_shap_three_groups.csv) | SHAP importance by content, exposure and other context |

## Figures

### Figure 01. Feature correlations with helpful votes

![Feature correlations with helpful votes](figures/01_feature_correlations_with_helpful_votes.png)

**What this chart shows.** The 20 features most strongly correlated with the number of helpful votes (Spearman's ρ, 2017–2022). Bars to the right mean the feature rises with votes, bars to the left mean it falls. Blue = context and structure, orange = LLM-extracted content.

**What it means.** Review length (ρ ≈ 0.27) and first-person words (ρ ≈ 0.22) are the strongest positive correlates. Among content features, the number of clauses is positive but clause *density* is negative, which largely reflects length: longer reviews contain more clauses but fewer per 100 words. These are one-at-a-time correlations, without controls, and even the largest is modest.

---

### Figure 02. Model performance by feature set

![Model performance by feature set](figures/02_model_performance_by_feature_set.png)

**What this chart shows.** Predictive performance of the same LightGBM model trained on three feature sets: context only, LLM content only, and both. Each point is the mean over 5 cross-validation folds, with ± 1 SD. Higher is better. The y-axis does not start at zero.

**What it means.** Content alone has some signal (ROC-AUC 0.649) but is clearly weaker than context alone (0.724). Combining both (0.721) is no better than context alone, so the LLM themes add essentially no predictive value once context is known.

---

### Figure 03. Helpful-vote rate by timing and photos

![Helpful-vote rate by timing and photos](figures/03_helpful_vote_rate_by_timing_and_photos.png)

**What this chart shows.** The percentage of reviews that received at least one helpful vote, split by how long after the product's first review they were posted and by whether they include a photo.

**What it means.** Two patterns add up. Reviews with photos get a vote roughly 1.6–2.0 times as often as reviews without, in every time window, and earlier reviews do better than later ones. An early review with a photo (49.8%) is about 2.5 times as likely to get a vote as a late review without one (19.9%). This is descriptive and does not show that adding a photo *causes* votes.

---

### Figure 04. SHAP feature importance

![SHAP feature importance](figures/04_shap_feature_importance.png)

**What this chart shows.** SHAP values for the 15 most important features of the combined model. Each dot is one review. Its horizontal position shows how much the feature pushed the prediction towards a helpful vote (right) or away from it (left), and its color shows whether the feature value was high (orange) or low (blue). Features are sorted by importance.

**What it means.** Long reviews are pushed strongly towards getting a vote and short ones away from it. Posting late after the product's first review lowers the prediction, photos raise it, and an unverified purchase can lower it substantially. The top four features describe length, timing and exposure; LLM content features appear only lower down, with small effects.

---

### Figure 05. SHAP interactions with photos and length

![SHAP interactions with photos and length](figures/05_shap_interactions_photos_and_length.png)

**What this chart shows.** Two SHAP dependence plots. The y-axis is the contribution of the feature on the x-axis to the prediction. Left: share of the review devoted to the Customer theme, colored by whether the review has photos. Right: whether the review mixes pros and cons, colored by review length.

**What it means.** Both contributions are small compared with the main drivers (note the y-axis scale). The spread of effects is widest for reviews entirely about the customer (share = 1) and for reviews with mixed sentiment, but neither plot shows a clean, consistent interaction with photos or length.

---

### Figure 06. Feature importance: 2017–2022 vs. 2023

![Feature importance: 2017–2022 vs. 2023](figures/06_feature_importance_2017_2022_vs_2023.png)

**What this chart shows.** Each feature's share of total SHAP importance, for a model of 2017–2022 (blue) and a separate model of 2023 (orange), for the 12 most important baseline features.

**What it means.** In 2023, review length (22.6% → 15.5%) and time since the product's first review (16.3% → 9.1%) matter relatively less, while the product's review count (13.7% → 19.1%) and verified purchase matter more. The shift coincides with the post-ChatGPT period, but it cannot be attributed to ChatGPT: the 2023 model uses far fewer reviews, and 2023 reviews have had less time to collect votes.

---

### Figure 07. OLS coefficients

![OLS coefficients](figures/07_ols_coefficients.png)

**What this chart shows.** Coefficients from an OLS regression of log(1 + helpful votes) on content and context features together, with year fixed effects. Each dot is the change in the outcome for a one-standard-deviation increase in the feature, and the whiskers are 95% confidence intervals. Orange = content, blue = context.

**What it means.** A whisker that crosses the dotted zero line means the association is not distinguishable from zero. Holding everything else constant, review length, photos and verified purchase have the largest positive associations. Some content themes are positive too (for example positive Product clauses), but their coefficients are much smaller.

---

### Figure 08. Importance: content vs. exposure vs. other context

![Importance: content vs. exposure vs. other context](figures/08_importance_content_vs_exposure_vs_context.png)

**What this chart shows.** The model's total SHAP importance divided into three blocks: LLM content, exposure and review age (how long and how visibly the review has been online), and all other context (trust, writing style, rating).

**What it means.** LLM content accounts for about 11% of importance. A large part of what is usually called "context" (44.1% of the total) is simply exposure and age, so "context beats content" should not be read as "trust signals beat content".

---

### Figure 09. ROC-AUC: cross-validation and 2023 holdout

![ROC-AUC: cross-validation and 2023 holdout](figures/09_roc_auc_cv_and_2023_holdout.png)

**What this chart shows.** ROC-AUC (how well the model ranks reviews with a vote above reviews without; 0.5 = random) for each feature set. Small dots are the five cross-validation folds, diamonds are the mean ± SD, and the star is the combined model trained on 2017–2022 and tested on 2023.

**What it means.** Context only and Combined perform the same within fold-to-fold variation, and Content only is clearly lower. On 2023 data the combined model reaches 0.703, close to its cross-validated 0.721, so its ability to *rank* reviews holds up over time.

---

### Figure 10. PR-AUC: cross-validation and 2023 holdout

![PR-AUC: cross-validation and 2023 holdout](figures/10_pr_auc_cv_and_2023_holdout.png)

**What this chart shows.** PR-AUC (how well the model finds the minority of reviews that got a helpful vote) for the same feature sets, plus the 2023 temporal holdout.

**What it means.** The ordering matches ROC-AUC: context ≈ combined > content. The 2023 value (0.319) is much lower than in cross-validation (0.493), but PR-AUC depends on how common the positive class is, and that fell from 25.6% of reviews to 16.8% in 2023. The drop should therefore not be read on its own as the model breaking down.

---

### Figure 11. Incremental R²: context vs. content

![Incremental R²: context vs. content](figures/11_incremental_r2_context_vs_content.png)

**What this chart shows.** How much variance in helpful votes (R²) each block explains, added in both orders. Top to bottom, each bar starts with one block and then adds the other; both bars end at the same full model.

**What it means.** Adding context on top of content raises R² by 0.075, while adding content on top of context raises it by only 0.003. Nearly everything the content themes explain is already captured by context. Even the full model explains only about 13% of the variance.

---

### Figure 12. OLS coefficients with adjusted significance

![OLS coefficients with adjusted significance](figures/12_ols_coefficients_with_significance.png)

**What this chart shows.** The same adjusted OLS coefficients as above, now marking statistical significance after a Bonferroni correction for multiple testing: filled dots remain significant (p < 0.05), hollow dots do not.

**What it means.** Several effects whose individual 95% interval excludes zero stop being significant once we account for testing many features at once. The robust findings are led by review length, photos, verified purchase and first-person words; only a few content themes survive, with small coefficients.

---

## Limitations

- The results are associations and predictions, not causal effects.
- Even the full OLS model explains only about 13% of the variance in helpful votes.
- 2023 reviews had less time to collect votes, and the 2023-only model is trained on far fewer reviews.
