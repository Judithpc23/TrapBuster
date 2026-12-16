"""Build data/amazon_timing_lookup.csv from the full (untracked, ~290 MB) feature table.

You do NOT need to run this to reproduce the results: the output is committed.
It is here to document where the file comes from.

The analysis notebooks need only three columns of a small part of the full table:
  * the earliest review of every product in the 35k sample   (AnalysisQ1)
  * the latest review in the full table, i.e. the data cutoff (AnalysisQ1)
  * all reviews by every reviewer in the 35k sample           (AnalysisQ2, posting bursts)

Usage, from the repository root:  python scripts/make_timing_lookup.py
"""
from pathlib import Path

import pandas as pd

data = Path(__file__).resolve().parents[1] / "data"
big = pd.read_csv(data / "amazon_reviews_eda_features.csv",
                  usecols=["parent_asin", "user_id", "timestamp"], dtype=str)
sample = pd.read_csv(data / "amazon_merged_final.csv", usecols=["parent_asin", "user_id"], dtype=str)

ts = pd.to_datetime(big["timestamp"], utc=True, format="ISO8601")
in_sample = big["parent_asin"].isin(set(sample["parent_asin"]))
first_per_product = ts[in_sample].groupby(big.loc[in_sample, "parent_asin"]).idxmin()

keep = big["user_id"].isin(set(sample["user_id"]))
keep.loc[first_per_product.values] = True
keep.loc[ts.idxmax()] = True

out = data / "amazon_timing_lookup.csv"
big[keep].to_csv(out, index=False, lineterminator="\n")
print(f"{out}: {keep.sum():,} of {len(big):,} rows, {out.stat().st_size / 1e6:.1f} MB")
