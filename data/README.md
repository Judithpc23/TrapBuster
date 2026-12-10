# Data

Raw and processed files are **not committed** (size and redistribution terms).

## Source
**Amazon Reviews 2023** (Hou et al., 2024, *Bridging Language and Items for Retrieval and Recommendation*, arXiv:2403.03952)
- Official page: https://amazon-reviews-2023.github.io/
- Hugging Face: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023
- Documented review fields: `rating, title, text, images, asin, parent_asin, user_id, timestamp, helpful_vote, verified_purchase`

## Our working sample
`Amazon_reviews_2023.csv` (zipped, ~233 MB uncompressed) -> processed by `notebooks/01_amazon_reviews_eda.ipynb` into `amazon_reviews_eda_features.csv.gz` (694,253 rows x 34 columns). Column meanings: `docs/data_dictionary.md`.

Shared copy (team): TrapBuster datasets folder on Google Drive (link in the main README).

## Reproduce
1. Obtain the raw sample (same source as above) and place the ZIP/CSV in `data/raw/`.
2. Run `notebooks/01_amazon_reviews_eda.ipynb` (set the input path in cell 3). It writes the feature table and summary tables.

## Labeled Fake/Real set
**TBD** - source and label provenance are being decided (see README, "Open decisions").
