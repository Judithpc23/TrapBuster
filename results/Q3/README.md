# Q3: Did low-trust reviews change after the launch of ChatGPT?

Source notebook: [AnalysisQ3.ipynb](../../notebooks/AnalysisQ3.ipynb)

## Main result

**Their share increased; there is little evidence that their content changed.**

| Evidence | Estimate | p-value |
|---|---:|---:|
| Jump in the share of low-trust reviews at launch (ITS) | +5.4 percentage points | 0.010 |
| Jump in positive Product clauses (ITS) | +0.130 | 0.14 |
| Jump in positive Customer clauses (ITS) | +0.026 | 0.54 |
| Jump in predicted content helpfulness (ITS) | +0.008 | 0.24 |
| DiD, positive Product clauses | +0.053 | 0.16 |
| DiD, positive Customer clauses | +0.021 | 0.41 |
| DiD, total clauses | +0.094 | 0.14 |
| DiD, exclamation marks | −0.039 | 0.25 |
| DiD, predicted content helpfulness (out-of-fold) | +0.006 | 0.035 |

The DiD finds a small relative increase in how helpful low-trust text *looks* to the model, but the ITS finds no significant jump in the same score, so that result should be treated as weak.

## How the results were obtained

### Input data

- `data/amazon_q1_ready.parquet`: 35,000 reviews from 2017 to 2023. **Run the Q1 notebook first** to create it.

### Steps

1. **Define trust groups.** *Low trust*: unverified purchase, or a single-review account with no photos and 5 stars. *High trust*: verified purchase with photos or from a repeat reviewer. *Standard*: everything else.
2. **Score the text.** Train a content-only LightGBM model to predict how likely a review is to receive a helpful vote based only on what it says.
3. **Compare 2022 with 2023** within low-trust reviews and plot yearly trends for all three groups (figure 01).
4. **Run a difference-in-differences regression** to test whether low-trust reviews changed more than other reviews after the launch, controlling for rating and product review volume, with robust standard errors.
5. **Recompute the score out-of-fold.** Score every 2017–2022 review with a model that never saw it (5 folds, grouped by reviewer), so those scores are comparable with 2023, and repeat the DiD.
6. **Fit an interrupted time series** on monthly averages, with a pre-existing trend, a level change and slope change at the launch, month-of-year effects and Newey–West standard errors (figure 02).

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
| [q3_did_oof.csv](data/q3_did_oof.csv) | Difference-in-differences result with the out-of-fold score |
| [q3_did_results.csv](data/q3_did_results.csv) | Difference-in-differences results for each outcome |
| [q3_its_monthly_series.csv](data/q3_its_monthly_series.csv) | Monthly series used in the interrupted time series |
| [q3_its_results.csv](data/q3_its_results.csv) | Trend, level-change and slope-change estimates |
| [q3_low_trust_2022_vs_2023.csv](data/q3_low_trust_2022_vs_2023.csv) | Low-trust reviews compared between 2022 and 2023 |
| [q3_top30_suspect_reviews_2023.csv](data/q3_top30_suspect_reviews_2023.csv) | 30 low-trust reviews from 2023 with the highest content-helpfulness score |

## Figures

### Figure 01. Yearly trends by trust group

![Yearly trends by trust group](figures/01_yearly_trends_by_trust_group.png)

**What this chart shows.** Yearly averages from 2017 to 2023 for four measures (product praise, personal-fit content, predicted content helpfulness and exclamation marks), separately for low-trust, standard and high-trust reviews. Shaded bands are 95% confidence intervals and the dashed line marks the launch of ChatGPT.

**What it means.** There is no obvious surge among low-trust reviews in 2023: their product praise, customer content and exclamation marks stay close to 2022 levels. Predicted helpfulness rises slightly, but within overlapping intervals. Note that this panel uses the first version of the score, partly predicted in-sample; Step 5 of the pipeline builds the out-of-fold version.

---

### Figure 02. Interrupted time series around the ChatGPT launch

![Interrupted time series around the ChatGPT launch](figures/02_interrupted_time_series_chatgpt_launch.png)

**What this chart shows.** An interrupted time series for low-trust reviews. Gray dots are monthly averages, the blue line is the fitted model (trend, seasonality and a possible break at the launch), and the orange dashed line is the counterfactual: what the model predicts if the pre-launch trend had simply continued. Each title reports the estimated jump at the launch, with its 95% CI and p-value.

**What it means.** The only clear jump is in the *share* of low-trust reviews, which rises by about 5.4 percentage points at the launch (p = 0.01). The jumps in product praise, customer content and predicted helpfulness are not significant, although product praise and predicted helpfulness show a significant downward change in slope afterwards. With only 9 post-launch months, this is evidence of a shift in time and not proof that ChatGPT caused it.

---

## Limitations

- Only 9 usable months after the launch, and the 2023 data end in September.
- The low-trust definition is broad: it covers about half of the sample.
- A change that coincides with the launch is not proof that ChatGPT or AI-written reviews caused it.
