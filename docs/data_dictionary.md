# Column dictionary - processed Amazon Reviews 2023 sample

Produced by `notebooks/01_amazon_reviews_eda.ipynb`. One row per review.

## Original fields (Hou et al., 2024)
| Column | Description |
|---|---|
| rating | Star rating given by the reviewer (1-5). |
| title | Review title. |
| text | Review body. |
| asin | Amazon Standard Identification Number of the product. |
| parent_asin | Parent ASIN grouping product variations. |
| user_id | Reviewer identifier. |
| timestamp | Submission time (stored as a UTC datetime in the processed CSV). |
| helpful_vote | Number of helpful votes. |
| verified_purchase | Whether Amazon verified the purchase. |

## Derived fields
| Column | Description |
|---|---|
| image_count, has_images | Number of attached images / at least one image (parsed from the serialized `images` field). |
| title_chars, text_chars | Characters in title / body. |
| title_word_count, word_count, review_word_count | Words in title / body / title + body. |
| first_person_count, first_person_any | Count of first-person pronouns (I, me, my, we, our) / at least one. |
| exclamation_count, question_count | Number of `!` / `?` in the text. |
| uppercase_ratio | Share of uppercase characters in the text. |
| helpful_any, helpful_log1p | `helpful_vote >= 1` / `log(1 + helpful_vote)`. |
| rating_group, rating_extreme | Positive/neutral/negative grouping / rating is 1 or 5. |
| review_year, review_month, review_day_of_week, review_hour_utc | Calendar parts of `timestamp`. |
| user_review_count | Reviews by the same `user_id` **in this sample** (computed over the whole sample - see caution). |
| asin_review_count, parent_asin_review_count | Reviews per product / product family **in this sample**. |
| repeat_reviewer | `user_review_count > 1`. |
| post_chatgpt_launch | Review submitted after 30 Nov 2022 (temporal reference only, not a causal claim). |

## Cautions
- `user_review_count`, `asin_review_count`, `parent_asin_review_count` are computed over the **entire** sample, so they include reviews posted *after* the target review. For any classifier, recompute them using only earlier reviews to avoid temporal leakage.
- Counts describe our sample, not the user's or product's full history on Amazon.
- `helpful_vote` grows with review age; control for time when comparing groups.
- The latest timestamp is 2023-09-09, so 2023 is incomplete.
