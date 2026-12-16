# Q2: Do fake reviews have a different signature from real reviews?

Source notebook: [AnalysisQ2.ipynb](../../notebooks/AnalysisQ2.ipynb)

## Main result

**Yes, with small effects on each individual feature.** Fake here means computer-generated (label `CG`); real means Amazon reviews from 2017–2022, assumed genuine. Samples are matched on review length (13,323 per group).

| Hypothesis | Fake | Real | Verdict |
|---|---:|---:|---|
| H1a: positive Product clauses per review | 2.38 | 1.63 | Supported (Cliff's δ = 0.19) |
| H1b: reviews that are only product praise | 30.2% | 19.8% | Supported (risk ratio 1.52) |
| H2a: reviews with any Customer clause | 34.4% | 51.3% | Supported (risk ratio 0.67) |
| H2b: Customer share of clauses | 15.1% | 23.1% | Supported (Cliff's δ = −0.18) |
| H2c: first-person words per 100 words | 4.54 | 6.19 | Supported (Cliff's δ = −0.20) |
| H3: fakes fail contextual checks | n/a | n/a | Proxy only (ρ = 0.64, 10 features) |

A classifier using content features separates the two sources with ROC-AUC 0.80.

## How the results were obtained

### Input data

- `data/train_fake_classified.csv`: 16,172 computer-generated reviews with the 8 LLM theme counts.
- `data/amazon_q1_ready.parquet`: the real reference sample. **Run the Q1 notebook first** to create it.
- `data/amazon_timing_lookup.csv`: all reviews by the sampled reviewers, used only for the posting-burst analysis (see `data/README.md`).

### Steps

1. **Load and harmonize** both datasets so that every derived feature is computed the same way in each group.
2. **Describe the fake reviews on their own**: ratings, categories, length, themes and correlations (figures 01 to 04).
3. **Match on review length.** Split word counts into 20 quantile bins and draw the same number of fake and real reviews from each bin (figure 05).
4. **Compare content profiles** of the matched samples (figures 06 and 07).
5. **Test H1** (generic product praise) and **H2** (less personal detail) with Mann–Whitney and chi-square tests (figures 08 and 09).
6. **Measure effect sizes** for all features with Cliff's delta and Holm-corrected p-values (figure 10).
7. **Control for length and rating** with a logistic regression on standardized features (figure 11).
8. **Test separability** with LightGBM and 5-fold stratified cross-validation, then inspect errors and SHAP values (figures 12 to 14).
9. **Examine H3 through a proxy.** The fake dataset has no verification flag, reviewer ID or timestamp, so compare low-trust and high-trust *real* reviews, plus reviewers with posting bursts (figures 15 and 16).
10. **Apply the decision rule.** A hypothesis is supported only if the direction matches, the Holm-adjusted p-value is below 0.05 and the effect is large enough (|δ| ≥ 0.147, or a risk ratio ≥ 1.25 or ≤ 0.80).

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
| [q2_classification_metrics.csv](data/q2_classification_metrics.csv) | Accuracy, precision, recall and F1 of the classifiers |
| [q2_effect_sizes_fake_vs_real.csv](data/q2_effect_sizes_fake_vs_real.csv) | Cliff's delta and Holm-adjusted p-values per feature |
| [q2_fake_descriptive_themes.csv](data/q2_fake_descriptive_themes.csv) | Prevalence and counts of each theme in fake reviews |
| [q2_hypothesis_summary.csv](data/q2_hypothesis_summary.csv) | Verdict for each hypothesis |
| [q2_logit_odds_ratios.csv](data/q2_logit_odds_ratios.csv) | Odds ratios from the logistic regression |

## Figures

### Figure 01. Fake reviews: rating, category and length

![Fake reviews: rating, category and length](figures/01_fake_reviews_rating_category_length.png)

**What this chart shows.** A profile of the 16,172 computer-generated reviews on their own: (a) their star ratings, (b) their product categories and (c) their length in words.

**What it means.** The fake reviews are heavily positive (60% give 5 stars, 80% give 4 or 5), spread fairly evenly over 10 categories, and have a median length of 41 words. The length distribution has several peaks, including one above 100 words, which is one reason length is matched before comparing them with real reviews.

---

### Figure 02. Fake reviews: theme prevalence

![Fake reviews: theme prevalence](figures/02_fake_reviews_theme_prevalence.png)

**What this chart shows.** (a) The percentage of fake reviews that contain at least one clause of each theme and sentiment (hatched bars are negative clauses). (b) How many clauses the LLM found per review.

**What it means.** Positive statements about the product dominate: 82% of fake reviews contain at least one. Every other theme appears in under a third of them, and positive Customer (personal) content in only 26%. A fake review contains 4.8 clauses on average.

---

### Figure 03. Fake reviews: theme correlations

![Fake reviews: theme correlations](figures/03_fake_reviews_theme_correlations.png)

**What this chart shows.** Spearman correlations between the eight theme counts and review length, within the fake reviews. Orange cells are positive correlations, blue cells negative, and pale cells close to zero.

**What it means.** Negative themes tend to appear together (for example Product− with Customer−, ρ = 0.52), and positive Product clauses move opposite to most negative ones. Length is mainly associated with positive Product clauses (ρ = 0.48), so longer fake reviews are to a large extent reviews with more product praise.

---

### Figure 04. Fake reviews: profile by category and rating

![Fake reviews: profile by category and rating](figures/04_fake_reviews_profile_by_category_and_rating.png)

**What this chart shows.** (a) For each category, the share of fake reviews that contain *only* product praise (blue) and the share that mention the customer at all (orange), with 95% confidence intervals. (b) For each star rating, the average share of positive clauses (blue) and the share of reviews with a Customer clause (orange).

**What it means.** The fake profile depends on the category: Tools and Sports lean towards generic praise, while Kindle and Books contain much more personal content. Panel (b) shows the text is consistent with the stars (about 2% positive clauses at 1★, 96% at 5★), so a mismatch between rating and text is not what gives these reviews away.

---

### Figure 05. Length matching: fake vs. real

![Length matching: fake vs. real](figures/05_length_matching_fake_vs_real.png)

**What this chart shows.** The distribution of review length for fake (orange) and real (blue) reviews, before and after matching the two samples on word count.

**What it means.** Before matching, the groups differ a lot in length, which alone could create differences in clause counts. After matching, the two distributions almost coincide, so the comparisons that follow are not driven by one group simply writing more.

---

### Figure 06. Mean clauses per theme: fake vs. real

![Mean clauses per theme: fake vs. real](figures/06_mean_clauses_per_theme_fake_vs_real.png)

**What this chart shows.** The average number of clauses per review for each theme and sentiment, in the length-matched fake and real samples. Error bars are 95% confidence intervals.

**What it means.** At the same length, fake reviews contain clearly more positive Product clauses (2.38 vs. 1.63) and more positive Seller clauses, while real reviews contain more Customer clauses and more negative clauses of every type.

---

### Figure 07. Theme shares: fake vs. real

![Theme shares: fake vs. real](figures/07_theme_shares_fake_vs_real.png)

**What this chart shows.** How the clauses of an average review are divided among the four themes, for fake and real reviews. Each bar is the mean of per-review shares; reviews with no clauses count as 0 in every theme, which is why a bar can end slightly short of 100%.

**What it means.** Both groups talk mostly about the product, but fake reviews do so more (67% vs. 59%) and give much less room to the customer's own situation (15% vs. 23%). This is the core of the fake content signature.

---

### Figure 08. H1: generic product praise

![H1: generic product praise](figures/08_h1_generic_product_praise.png)

**What this chart shows.** A test of H1 (fake reviews over-use generic product praise). (a) The distribution of positive Product clauses per review. (b) The percentage of reviews that contain nothing but positive Product clauses, with 95% confidence intervals.

**What it means.** H1 is supported. Fake reviews are less likely to have zero product praise and more likely to have a lot of it, and 30.2% of them are *only* product praise compared with 19.8% of real reviews (about 1.5 times as often).

---

### Figure 09. H2: personal customer detail

![H2: personal customer detail](figures/09_h2_personal_customer_detail.png)

**What this chart shows.** A test of H2 (fake reviews lack personal detail). (a) The percentage of reviews with at least one Customer clause. (b) The cumulative distribution of first-person words per 100 words: a curve that rises earlier (further left) belongs to a group that uses fewer first-person words.

**What it means.** H2 is supported on both measures. Only 34.4% of fake reviews mention anything about the customer, against 51.3% of real ones, and the orange curve lies to the left of the blue one, meaning fake reviews use less "I / me / my".

---

### Figure 10. Effect sizes: fake vs. real

![Effect sizes: fake vs. real](figures/10_effect_sizes_fake_vs_real.png)

**What this chart shows.** The effect size (Cliff's delta) of every feature in the fake vs. real comparison. Orange bars are higher in fake reviews, blue bars higher in real reviews, gray bars are not significant after Holm correction. The dotted lines at ±0.147 mark the threshold for a "small" effect.

**What it means.** The largest differences are fewer first-person words, a smaller Customer share and more positive Product clauses. Even these are *small* effects, and most features fall inside the dotted lines (negligible). The signature is real but subtle, and no single feature would identify a fake review by itself.

---

### Figure 11. Logistic regression odds ratios

![Logistic regression odds ratios](figures/11_logistic_regression_odds_ratios.png)

**What this chart shows.** Odds ratios from a logistic regression predicting whether a review is fake, with all features in the model at once and controls for length and star rating (gray). Values to the right of the dotted line at 1 make "fake" more likely, values to the left make it less likely. Whiskers are 95% confidence intervals.

**What it means.** Holding the other features constant, one SD more first-person language lowers the odds of being fake by about 33% (OR 0.67), and more positive Customer content lowers them by about 17%. More Product clauses raise the odds by about 26–27%, whether they are positive or negative, which suggests that *focus on the product* is part of the signal and not only praise.

---

### Figure 12. Classifier performance by feature set

![Classifier performance by feature set](figures/12_classifier_performance_by_feature_set.png)

**What this chart shows.** How well a classifier separates fake from real reviews using only length, only content features, or content plus star rating. Points are means over 5 folds (± SD), the dashed line is random guessing, and the y-axis does not start at zero.

**What it means.** Length alone is close to chance (0.55), which confirms that the matching largely worked. Content features reach a ROC-AUC of 0.80, so the two sources are quite separable by *what they talk about*, and adding the rating helps only marginally. This shows the datasets differ; it is not proof of fraud detection.

---

### Figure 13. Classifier confusion matrices

![Classifier confusion matrices](figures/13_classifier_confusion_matrices.png)

**What this chart shows.** Out-of-fold predictions of the two content-based classifiers against the true labels. The diagonal cells are correct classifications, the off-diagonal cells are errors.

**What it means.** The content model catches about 74% of fake reviews (recall), and about 71% of the reviews it flags are actually fake (precision). It also wrongly flags about 30% of real reviews, which would be far too many to use it on its own for moderation.

---

### Figure 14. Classifier SHAP feature importance

![Classifier SHAP feature importance](figures/14_classifier_shap_feature_importance.png)

**What this chart shows.** SHAP values for the content classifier. Each dot is a review: dots to the right pushed the prediction towards *fake*, dots to the left towards *real*, and the color shows whether that feature's value was high (orange) or low (blue).

**What it means.** First-person language is the most important feature, and high values push strongly towards *real*. A high share of positive clauses pushes towards *fake*. Several features have orange dots on both sides, which means their effect is non-linear or depends on the other features.

---

### Figure 15. H3: fake signature vs. low-trust signature

![H3: fake signature vs. low-trust signature](figures/15_h3_fake_signature_vs_low_trust_signature.png)

**What this chart shows.** A proxy test of H3. Each dot is a content feature. The x-axis shows how much that feature differs between low-trust and high-trust *real* reviews, and the y-axis how much it differs between *fake and real* reviews. Dots in the top-right or bottom-left quadrant move in the same direction in both comparisons.

**What it means.** Most features point the same way (ρ = 0.64): for example, product praise is higher and customer detail lower both in fakes and in low-trust reviews. The evidence is weak, though: it rests on 10 features, p ≈ 0.048, and no fake review's verification status or posting time was observed.

---

### Figure 16. H3: content by trust group and posting burst

![H3: content by trust group and posting burst](figures/16_h3_content_by_trust_group_and_posting_burst.png)

**What this chart shows.** Among real reviews only, the percentage that are pure product praise (top row) and the percentage that mention the customer (bottom row), split by trust group (left) and by whether the reviewer posted several reviews within 24 hours (right). Error bars are 95% confidence intervals.

**What it means.** Low-trust reviews contain far more product-only praise (36.0%) than high-trust ones (21.5%), although the relationship is not a simple gradient, since standard reviews are lowest (7.2%). Reviewers with posting bursts also show somewhat more pure praise (29.6% vs. 24.4%). Customer mentions vary much less across all groups.

---

## Limitations

- Fake and real reviews come from different datasets, so differences may partly reflect the source, year or product mix.
- `CG` means computer-generated, which is not the same as fraudulent.
- H3 could not be tested directly on fake reviews.
- Cross-validation could not be grouped by reviewer, so the AUCs may be optimistic.
