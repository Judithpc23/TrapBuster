# Data

Small derived files used by the notebooks are committed in this folder. The raw Amazon sample and the large feature table are **not** committed (size); they are in the team's Google Drive folder (link in the main README).

## Files in this folder

| File | Rows | What it is | Made by | Used by |
|---|---|---|---|---|
| `teil_1.csv`, `teil_2.csv`, `teil_3.csv` | 11,666 / 11,666 / 11,668 | The 35,000-review Amazon sample split into 3 date-ordered parts for LLM classification. Columns: `combined_text` (title + text), `timestamp`, `row_id`. | Sampled from the working sample (5,000 reviews per year, 2017 to 2023) | `02a` (input to the LLM) |
| `train_fake_classified.csv` | 16,172 | Machine-generated reviews (label `CG`) with the 8 LLM theme counts. Columns: `row_id, category, rating, label, text_`, `product_pos, product_neg, customer_pos, customer_neg, purchase_pos, purchase_neg, seller_pos, seller_neg`. | `02b` | `AnalysisQ2` (fake side) |
| `amazon_q1_ready.parquet` | 35,000 | Final analysis table for the Amazon sample: original and derived review fields, the 8 theme counts, plus `total_clauses`, `clause_density_per_100w`, the four `*_share` columns, `total_pos_clauses`, `total_neg_clauses`, `has_mixed_sentiment`, `days_since_first_asin_review`, `days_until_cutoff`. | `AnalysisQ1` (data-preparation cell) | `AnalysisQ1`, `AnalysisQ2`, `AnalysisQ3` |

Column meanings for the Amazon fields: [`../docs/data_dictionary.md`](../docs/data_dictionary.md).

## Not in the repository

| File | Size | Why / where |
|---|---|---|
| `Amazon_reviews_2023.csv` (zip) | ~233 MB | Raw working sample (701,528 rows). Team Google Drive. |
| `amazon_reviews_eda_features.csv` | ~290 MB | Output of `01`: 694,253 rows x 34 columns after removing 7,275 exact duplicates. Needed by `02a` (product-level features) and by the posting-burst proxy in `AnalysisQ2`. Team Google Drive. |
| `train_fake.csv` | n/a | Input of `02b`: the CG half of the training split of *modern-fake-reviews*. Download from Hugging Face (below). |

## Sources

- **Amazon Reviews 2023** (Hou et al., 2024, *Bridging Language and Items for Retrieval and Recommendation*, arXiv:2403.03952). Official page: https://amazon-reviews-2023.github.io/ · Hugging Face: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023. Documented fields: `rating, title, text, images, asin, parent_asin, user_id, timestamp, helpful_vote, verified_purchase`. It has no fake-review labels.
- **modern-fake-reviews** (Flowerly, Hugging Face, CC-BY-4.0, no accompanying paper): https://huggingface.co/datasets/Flowerly/modern-fake-reviews. Labels `CG` (written by DeepSeek-v4-pro, each grounded on a paired real review and matched on category, rating and approximate length) and `OR` (original human reviews from the Kaggle dataset of Salminen et al.). **We use only the `CG` half of the training split** (16,172 reviews). The real reference for Q2 is Amazon reviews up to 2022, assumed genuine. The labels mean machine authorship, not deceptive intent.

## How the files are produced

```
Amazon_reviews_2023.csv ──01_amazon_reviews_eda──> amazon_reviews_eda_features.csv (694,253 x 34)
        │ sample 5,000 reviews per year (2017–2023)
        ▼
teil_1/2/3.csv ──02a_llm_content_extraction_amazon_reviews (Qwen2.5-3B-Instruct, Colab T4)──> 8 theme counts per review
        │ merge + derived features (AnalysisQ1, data-preparation cell)
        ▼
amazon_q1_ready.parquet ──> AnalysisQ1 / AnalysisQ2 / AnalysisQ3

train_fake.csv (CG half) ──02b_llm_content_extraction_fake_reviews──> train_fake_classified.csv ──> AnalysisQ2
```

Classification of each Amazon part took about 3 hours on a Colab T4 GPU, so the classified files are committed instead of being re-generated.

## Reproduce

1. Get the large files from the team Google Drive and the `CG` file from Hugging Face.
2. `01_amazon_reviews_eda.ipynb`: set the input path in the upload cell; it writes the feature table and summary tables.
3. `02a` and `02b` (Colab with a T4 GPU): classify the 3 parts and the fake file. Set `INPUT_CSV`, `CHECKPOINT_CSV` and `FINAL_OUTPUT_CSV` for each part.
4. `AnalysisQ1`, `AnalysisQ2`, `AnalysisQ3`: Colab reads the files from Google Drive (`out_dir` or `BASE_DIR` at the top of each notebook). Outside Colab, copy the files of this folder to one directory and set `Q2_BASE_DIR` for `AnalysisQ2`; in `AnalysisQ1` and `AnalysisQ3` edit `out_dir`.

## Cautions

- `user_review_count` and the product counts are computed over the whole sample, so they include later reviews. Treat them as descriptors of exposure, not as information available at posting time.
- The Amazon sample ends on 3 September 2023 (the full file on 9 September 2023), so 2023 is incomplete.
- The committed Amazon files contain review text for reproducibility of this course project. Do not reuse them outside it; cite Hou et al. (2024) for the data.
