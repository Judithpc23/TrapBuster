"""Shared look for every figure in the Q1, Q2 and Q3 notebooks."""
import matplotlib as mpl
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap

BLUE, ORANGE, AQUA, YELLOW, VIOLET = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"
GRAY, LIGHT_GRAY, INK, MUTED = "#8c8c88", "#c9c9c5", "#222220", "#5f5f5b"

# Diverging map (blue - neutral - orange) for correlations and SHAP feature values
DIVERGING = LinearSegmentedColormap.from_list("tb_div", ["#1757ac", "#84b9f3", "#ececea", "#f8a67c", "#c94f12"])
FEATURE_CMAP = LinearSegmentedColormap.from_list("tb_feat", [BLUE, "#8a6fc0", ORANGE])
SEQUENTIAL = LinearSegmentedColormap.from_list("tb_seq", ["#eef5fe", "#84b9f3", "#1757ac"])


def apply_style():
    sns.set_theme(style="white", context="notebook", rc={
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
        "figure.facecolor": "white", "savefig.facecolor": "white",
        "font.size": 10.5, "text.color": INK,
        "axes.titlesize": 12, "axes.titleweight": "semibold", "axes.titlelocation": "left",
        "axes.titlepad": 12, "axes.titlecolor": INK,
        "axes.labelsize": 10.5, "axes.labelcolor": MUTED, "axes.labelpad": 7,
        "axes.edgecolor": LIGHT_GRAY, "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True,
        "grid.color": "#ececea", "grid.linewidth": 0.8,
        "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "legend.fontsize": 9, "legend.frameon": False,
        "figure.titlesize": 14, "figure.titleweight": "bold",
        "patch.edgecolor": "white", "patch.linewidth": 0.8, "patch.force_edgecolor": True,
        "lines.linewidth": 2, "lines.markersize": 6,
    })


_NAMES = {
    "review_word_count": "Review length (words)",
    "word_count": "Review length (words)",
    "log_word_count": "Review length (log words)",
    "title_word_count": "Title length (words)",
    "first_person_count": "First-person words",
    "first_person_per_100w": "First-person words / 100 words",
    "clause_density_per_100w": "Clauses / 100 words",
    "total_clauses": "Total clauses",
    "total_pos_clauses": "Positive clauses",
    "total_neg_clauses": "Negative clauses",
    "days_since_first_asin_review": "Days since product's first review",
    "days_until_cutoff": "Review age (days to cutoff)",
    "parent_asin_review_count": "Product's review count",
    "user_review_count": "Reviewer's review count",
    "repeat_reviewer": "Repeat reviewer",
    "verified_purchase": "Verified purchase",
    "has_images": "Has photos",
    "image_count": "Number of photos",
    "rating": "Star rating",
    "rating_extreme": "Extreme rating (1 or 5 stars)",
    "rating_five": "5-star rating",
    "exclamation_count": "Exclamation marks",
    "question_count": "Question marks",
    "uppercase_ratio": "Uppercase ratio",
    "has_mixed_sentiment": "Mixed sentiment",
    "positive_share": "Share of positive clauses",
    "product_only_pos": "Product-only praise",
    "customer_any": "Any customer clause",
}
for _t in ("product", "customer", "purchase", "seller"):
    _NAMES[f"{_t}_pos"] = f"{_t.capitalize()} (+)"
    _NAMES[f"{_t}_neg"] = f"{_t.capitalize()} (−)"
    _NAMES[f"{_t}_share"] = f"{_t.capitalize()} share"


def pretty(name):
    return _NAMES.get(name, str(name).replace("_", " "))


def pretty_list(names):
    return [pretty(n) for n in names]
