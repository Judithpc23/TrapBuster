# Beyond Helpfulness Votes: Thematic Content & Trust in Amazon Reviews

**Technical Report**

Web & Data Science 2026/27, Politecnico di Milano

Team 3: Carlotta Amelie Streiber, Judith Isabel Pérez Conde

Repository: https://github.com/Judithpc23/TrapBuster

## Abstract

We examine whether the textual content of Amazon reviews or their contextual metadata better explains helpful-vote outcomes, and whether thematic signatures can distinguish computer-generated reviews from a real-review reference. We use a 694,253-review processed Amazon sample, a 35,000-review classified subsample with 5,000 reviews per year from 2017–2023, and 16,172 computer-generated reviews (`CG`) from the modern-fake-reviews dataset. A Qwen2.5-3B-Instruct model extracts positive and negative clause counts for Product, Customer, Purchase and Seller themes. Context is more predictive than content for helpful votes: in 2017–2022 cross-validation, a context-only model reached ROC-AUC 0.724 and PR-AUC 0.497, compared with 0.649 and 0.386 for content only. The increment in OLS R² when content was added to context was only 0.003. Length-matched analysis shows that computer-generated reviews contain more positive Product clauses and fewer Customer clauses and first-person words, but individual effect sizes are small. The content classifier reached ROC-AUC 0.80, although it would generate many false positives and is not evidence of fraud detection. Finally, the share of low-trust Amazon reviews showed a significant level increase of 5.4 percentage points around the ChatGPT launch, but no significant simultaneous increase was found in positive Product or Customer clauses or in the out-of-sample predicted helpfulness score. These findings describe associations, not causal effects.

## 1. Introduction

### 1.1 Motivation

Helpful-vote counts are the usual observable proxy for review quality, but they do not measure whether a review provides useful personal experience. Their value also reflects exposure: an old review has had more time to collect votes, while a visible review may benefit from timing or product popularity. Contextual metadata can therefore dominate a model even when it is weaker than the text as a description of review quality.

The project addresses this distinction by separating what a review says from the conditions under which it was posted. We extend the approach of Erlebach et al. (2025), which decomposes review text into thematic clauses, by combining an eight-number content profile with Amazon metadata and explainable models.

### 1.2 Research questions

- **Q1 — Content vs. context:** On the Amazon Reviews 2023 data, do Product and Customer-fit clauses or contextual factors such as timing, verified purchase and photos dominate helpful-vote outcomes?
- **Q2 — Fake vs. real signatures:** Do fake reviews, including AI-generated reviews, overload on generic positive Product claims, lack personal Customer detail and differ in contextual trust signals?
- **Q3 — 2022 vs. 2023 shift:** Did the thematic and trust profile of reviews change after the 30 November 2022 ChatGPT launch, particularly for low-trust reviews?

## 2. Data

| Source | Size | Period | Labels | Role |
|---|---:|---|---|---|
| Amazon Reviews 2023 | 571.54M reviews; 54.51M users | May 1996–Sep. 2023 | None | Source of the Amazon samples |
| Working Amazon sample | 694,253 reviews; 631,986 reviewers; 112,565 products | Nov. 2000–9 Sep. 2023 | None | EDA and exposure features |
| Classified Amazon sample | 35,000 reviews; 5,000 per year | 2017–2023 | 8 LLM counts | Q1–Q3 |
| modern-fake-reviews, CG half | 16,172 reviews | Not provided | Machine-generated | Q2 fake side |

### 2.1 Amazon Reviews 2023

Amazon Reviews 2023 contains product, user, text and contextual fields, including rating, title, text, images, ASIN, parent ASIN, user ID, timestamp, helpful_vote and verified_purchase (Hou et al., 2024). It has no fake-review labels. The working sample contains 694,253 reviews, with timestamps from November 2000 to 9 September 2023. It is 90.5% verified, and only 6.81% of reviewers appear more than once, so reviewer histories are short and sparse.

We computed a serialised-image count and image indicator, text and title lengths, first-person pronoun counts, exclamation and question counts, uppercase ratio, helpful_vote ≥ 1, log(1 + helpful_vote), calendar fields, and a post-ChatGPT-launch indicator. Product and reviewer counts are computed over this sample and are consequently exposure descriptors, not strictly information available at posting time.

The classified sample contains exactly 5,000 Amazon reviews for each year from 2017 through 2023. It was drawn from the working sample and date-ordered for classification. The Amazon-side split ends 3 September 2023, and the complete working sample ends 9 September 2023, so 2023 is incomplete.

### 2.2 Fake-review data

We use the `CG` half of the modern-fake-reviews training split. These 16,172 reviews were written by DeepSeek-v4-pro and grounded on short passages of paired real reviews, with category, rating and approximate length matched during dataset construction. The label denotes machine authorship, not deceptive intent or dishonest Amazon posting behaviour. All fake texts come from one generator.

As a real reference for Q2 we use Amazon reviews posted in 2017–2022 and assume they are genuine. This assumption is imperfect: the Amazon data has no fake labels. The fake and real sources also have different formats and category mixes. Amazon comparisons use title plus text, while fake comparisons use text only.

The fake set has no `verified_purchase`, `user_id`, `timestamp`, image field or helpful votes. H3 can therefore only be tested indirectly in real Amazon data.

## 3. Methods

### 3.1 Content extraction

Each review was processed by Qwen2.5-3B-Instruct in 4-bit quantisation on a single Colab T4 GPU. The structured prompt instructed the model to split review text into clauses and count positive and negative clauses in four themes:

- Product: the product itself or its attributes.
- Customer: personal circumstances or the customer's experience.
- Purchase: ordering, delivery, packaging and transaction details.
- Seller: seller or service behaviour.

The output required exactly eight integer keys. Decoding was deterministic, review text was truncated to 1,500 characters and Amazon input combined title and text. Reviews were checkpointed every 200 rows and unparsable outputs were rerun. All 16,172 fake reviews were parsed successfully; the Amazon-side problematic outputs were rerun.

We derive total clauses, clause density per 100 words, the share of each theme and an indicator of mixed positive/negative sentiment. The extracted themes are noisy because they come from a 3B-parameter model and a single prompt, and a complete human ground truth has not yet been produced.

### 3.2 Q1: helpfulness

The Q1 outcome is log(1 + helpful_vote). The training period is 2017–2022; 2023 is a temporal holdout. Content predictors are the eight theme counts and mixed-sentiment indicator. Context predictors include rating, extreme rating, verified purchase, image count, text and title length, first-person and punctuation counts, upper-case ratio, user and product history, timing and year fixed effects.

We fit LightGBM models on context only, content only and both feature sets. Five-fold cross-validation is grouped by reviewer, and user-clustered standard errors are used for OLS. We standardise predictors and report OLS coefficients, confidence intervals and Bonferroni-adjusted p-values. LightGBM predictions are complemented by out-of-fold SHAP values. Exposure, content and other context are also grouped in a SHAP importance analysis.

### 3.3 Q2: fake vs. real

The fake and real samples are matched on review length in 20 quantile bins, producing 13,323 reviews per group. Differences are tested with Mann–Whitney tests and Holm correction, and supported hypotheses must meet all of the following: the hypothesised direction, Holm-adjusted p < 0.05, and |Cliff's δ| ≥ 0.147 or a corresponding rate ratio of at least 1.25 or at most 0.80.

A logistic regression controls for log length and rating. Its odds ratios describe associations with the fake label, not detection in an operational setting. A LightGBM classifier uses content and rating features with five-fold stratified cross-validation. Since source grouping by reviewer is not possible for the fake set, this result may be optimistic.

### 3.4 Q3: pre/post ChatGPT shift

We define low-trust reviews as unverified purchases or as reviews by a single-review account with no images and a 5-star rating. High-trust reviews are verified purchases with images or reviews from repeat reviewers; the remaining cases are standard.

We fit monthly interrupted time series (ITS) regressions for January 2017–September 2023 with event date 30 November 2022. The models include a trend, post-launch level change, post-launch slope change and month-of-year effects, using Newey–West standard errors. Difference-in-difference (DiD) models compare low-trust with the rest of the sample after the launch. The out-of-fold DiD version uses a content-helpfulness score that is trained only on earlier reviews, avoiding in-sample reuse.

## 4. Results

### 4.1 Descriptive Amazon sample

The working sample is highly positive overall: 90.5% of reviews are verified and 71.3% give 4 or 5 stars. The 2017–2023 classified sample contains 5,000 reviews per year, while 2023 is incomplete and ends before full-year exposure can accumulate.

The data dictionary and notebooks contain exact column definitions and cleaning decisions. The main reproducibility files are `amazon_q1_ready.parquet`, `train_fake_classified.csv`, the Q1–Q3 result tables and the analysis notebooks.

### 4.2 Q1: content vs. context

Context alone performed substantially better than content alone in cross-validation. Context reached ROC-AUC 0.724 and PR-AUC 0.497; content reached 0.649 and 0.386. The combined model reached 0.721 and 0.493, essentially matching context and showing that content adds little predictive value after metadata is known. RMSE on log(1 + helpful_vote) followed the same pattern: 0.521 for context, 0.559 for content and 0.523 combined.

OLS explains only 13.1% of the variance in log(1 + helpful_vote) in the full model. Context alone explained R² 0.128 and content alone R² 0.055. Adding content to context increased R² by 0.003, while adding context to content increased R² by 0.075.

The largest adjusted OLS associations are not thematic. A one-standard-deviation increase in review word count was associated with a 0.123 increase in log(1 + helpful_vote), with 95% CI [0.099, 0.146]. Photos were associated with a 0.071 increase and verified purchase with a 0.041 increase. First-person word count was associated with a 0.034 increase. Positive Product clauses (0.020), positive Seller clauses (0.016), negative Seller clauses (0.015) and other small content coefficients remained much smaller, although several passed Bonferroni correction.

SHAP results show that review length (22.6%), days since the product's first review (16.3%), review age (14.1%) and the product's review count (13.7%) dominate; image presence and verified purchase contribute about 4.7% each. Exposure/review age accounted for 44.1% of SHAP importance, other context 45.3%, and extracted content only 10.7%. The temporal holdout on 2023 retained a ROC-AUC of 0.703, but PR-AUC fell to 0.319. The latter result was accompanied by a lower positive-class prevalence (16.8% vs. 25.6%), so it should not be interpreted alone as model degradation.

**Answer to Q1:** contextual and exposure variables explain helpful votes much better than the extracted thematic profile. Product and Customer clauses contribute small, controlled associations, but they do not dominate helpful-vote prediction.

### 4.3 Q2: fake vs. real

After matching 13,323 fake and real reviews on length, fake reviews have 2.38 positive Product clauses per review versus 1.63 for real reviews (Cliff's δ = 0.19). Product-only positive reviews comprise 30.2% of fakes and 19.8% of real reviews, a risk ratio of 1.52.

Only 34.4% of fake reviews contain a Customer clause, compared with 51.3% of real reviews (risk ratio 0.67). The Customer share of clauses is 15.1% for fakes and 23.1% for real reviews (δ = −0.18). First-person words per 100 words are 4.54 in fakes versus 6.19 in real reviews (δ = −0.20).

All five supported hypotheses concern small or moderate feature-level differences rather than an unambiguous fraud signature. In a logistic model controlling for length and rating, positive Product and negative Product clauses increase the odds of the fake label (OR 1.27 and 1.26), while positive Customer and first-person language lower it (OR 0.83 and 0.67).

The content-based classifier reaches ROC-AUC 0.80. Out-of-fold metrics are accuracy 72.1%, precision 71.1%, recall 74.5% and F1 0.728. Adding rating improves this marginally to accuracy 72.8%, precision 71.8%, recall 75.2% and F1 0.735. This separation does not prove that an AI detector can operate in the wild: the datasets differ in source, format and category mix.

H3 cannot be tested directly. The fake set has no contextual fields. As a proxy, the feature-level differences between fake and real reviews correlate with differences between low-trust and high-trust real reviews (Spearman ρ = 0.64). Low-trust real reviews contain more product-only praise (36.0%) than high-trust real reviews (21.5%), and posting bursts show somewhat more product-only praise (29.6% vs. 24.4%). These patterns are consistent with the hypothesis but do not establish that fakes fail Amazon-specific checks.

**Answer to Q2:** the fake set has a detectable thematic signature, especially more positive Product focus and less Customer detail, but no individual feature cleanly identifies it. H3 remains an indirect proxy rather than a direct result.

### 4.4 Q3: 2022 vs. 2023

In the monthly interrupted time series, the share of low-trust reviews increases by 5.4 percentage points at the ChatGPT launch (95% CI [1.3, 9.5], p = 0.010). No significant level shift appears in positive Product clauses (+0.130, p = 0.14), positive Customer clauses (+0.026, p = 0.54), or the predicted out-of-sample helpfulness score (+0.008, p = 0.24).

The standard DiD is not significant for positive Product clauses (+0.053, p = 0.163), positive Customer clauses (+0.021, p = 0.407), total clauses (+0.094, p = 0.135), or exclamation marks (−0.039, p = 0.252). It finds a small disproportionate increase in predicted helpfulness (+0.0078, p = 0.007). The out-of-fold score gives a similar small coefficient (+0.0061, 95% CI [0.00043, 0.01185], p = 0.035).

ITS also finds significant post-launch slope changes for positive Product clauses and predicted helpfulness, but with few post-launch months and a non-random event date, these estimates should be interpreted cautiously.

**Answer to Q3:** low-trust prevalence rises around the launch, but the evidence does not show a clear increase in helpful-sounding thematic clauses in low-trust reviews. The weak DiD signal in predicted helpfulness is insufficient to attribute a content shift to ChatGPT or AI-generated reviews.

## 5. Evaluation and Error Analysis

### 5.1 Quantitative checks

The analysis results are reproducible from the committed LLM-classified data and notebooks; the LLM extraction itself is documented but not one-click reproducible. Cross-validation is reviewer-grouped for Q1, OLS uses year fixed effects and reviewer-clustered errors, and Q2 applies a prespecified effect-size rule rather than p-values alone. Q3 reports both ITS and DiD and distinguishes out-of-sample from in-sample scoring.

The most important unresolved validation step is human review of 40–50 extracted or flagged reviews. This should compare the Qwen output with a human-coded clause profile and report agreement by theme and sentiment, disagreement types and cases in which truncation or unclear boundaries affect the result. No manual agreement metric can be claimed until this audit is performed.

### 5.2 Source and model checks

The 2023 holdout and OOF analyses provide temporal checks, but they do not eliminate exposure bias or source differences. The Q2 classifier is likely overly optimistic because fake data are not grouped across accounts and the two sources are structurally distinct. Q3 has only nine post-launch months and 2023 exposure is short.

## 6. Limitations

**Sample and exposure.** The Amazon subsample is 35,000 of 571.54 million reviews and is not representative of Amazon as a whole. It covers 2017–2023, with 2023 incomplete and 5,000 reviews only. Review age and product or user exposure correlate with helpful votes, and review/product counts include later reviews; we treat them as exposure descriptors rather than posting-time features.

**Outcomes.** Helpful votes are socially mediated and affected by interface ranking and review age. They are not an objective score of review quality.

**Fake labels.** All fake examples come from one machine-generated dataset and one generator. Computer-generated text is not necessarily fraudulent, and real Amazon reviews may contain undetected machine-generated or deceptive content. The source mismatch may explain part of Q2. The fake dataset also over-represents shipping and packaging language in the Seller theme.

**Extraction quality.** Qwen2.5-3B-Instruct is small relative to human coding, uses a single prompt and deterministic decoding and truncates text to 1,500 characters. Clause boundaries, especially between Product and Customer, are uncertain. Extraction errors attenuate associations and may differ by data source.

**Context.** Unverified purchase is a weak signal and not proof of inauthenticity. Reviewer bursts and low-trust status are proxies. Low-trust is broad and covers about half of the sample.

**Causality.** Q1 and Q2 are observational or predictive. Q3 is an ITS/DiD-style comparison of time periods, not a causal estimate of ChatGPT or AI-review generation.

**Multiple testing.** We use corrections and effect thresholds, but small effects can remain practically unimportant. Confidence intervals and effect sizes are more informative than p-values alone.

## 7. Conclusion

Context and exposure explain Amazon helpful-vote outcomes more reliably than the extracted thematic content. Photos, verified purchase and review length are stronger controlled predictors than individual clause counts, and even the full model explains only about 13% of variance.

At the same length, machine-generated reviews show a more generic Product-positive signature and less personal Customer detail than real Amazon reviews. The differences are modest enough that no theme should be used alone to label fraud. The classifier is useful for analysing source separation, not for moderation.

Finally, the low-trust share rises at the ChatGPT launch, but there is insufficient evidence that low-trust review content becomes more helpful-sounding or that thematic composition changes in response to the launch. The weak positive DiD score and the absent ITS level change must not be attributed to ChatGPT or AI-written reviews.

## References

Erlebach, S., Züllig, K., Kupfer, A., Embacher, L., & Zimmermann, S. (2025). Beyond helpfulness votes: Examining the helpfulness of content in online customer review text. *Decision Support Systems, 200*, 114502.

Hou, Y., Li, J., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). Bridging language and items for retrieval and recommendation. *arXiv:2403.03952*.

Flowerly. Modern-fake-reviews dataset. Hugging Face. CC-BY-4.0.
