from pathlib import Path
from datetime import datetime
import re

import pandas as pd


def create_labeling_template(
    input_csv="data/processed/reviews_cleaned.csv",
    output_csv="data/labeled/reviews_to_label.csv",
    sample_size=500,
):
    """Create CSV template for manual sentiment labeling."""
    df = pd.read_csv(input_csv)

    sample_df = df.sample(n=min(sample_size, len(df)), random_state=42).copy()
    sample_df["Sentiment"] = ""

    label_df = sample_df[["Nama Wisata", "Username", "Review", "Rating", "Sentiment"]]

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        label_df.to_csv(output_path, index=False)
    except PermissionError:
        # Fallback when the original file is open in another application.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = output_path.with_name(f"{output_path.stem}_{timestamp}{output_path.suffix}")
        label_df.to_csv(output_path, index=False)
        print("Output file is currently in use. Saved to fallback file instead.")

    print(f"Labeling template created: {output_path}")
    print(f"Total reviews to label: {len(label_df)}")
    print("\nINSTRUCTIONS FOR LABELING:")
    print("1. Open the CSV in Excel/Google Sheets")
    print("2. For each review, fill 'Sentiment' column with:")
    print("   - 'Positive' (if review praises or expresses satisfaction)")
    print("   - 'Negative' (if review complains or criticizes)")
    print("   - 'Neutral' (if mixed or factual)")
    print("3. Save the file after labeling")

    return label_df


def create_rebalance_template(
    full_csv="data/processed/reviews_cleaned.csv",
    labeled_csv="data/labeled/reviews_labeled.csv",
    output_csv="data/labeled/reviews_rebalance_candidates.csv",
    sample_size=300,
):
    """Create targeted labeling pool to add more negative/neutral samples."""
    full_df = pd.read_csv(full_csv)
    labeled_df = pd.read_csv(labeled_csv)

    if "Review" not in full_df.columns or "Review" not in labeled_df.columns:
        raise KeyError("Column 'Review' must exist in both full and labeled CSV files")

    unlabeled = full_df[~full_df["Review"].isin(labeled_df["Review"])].copy()

    negative_keywords = [
        "mahal",
        "kotor",
        "kecewa",
        "rusak",
        "buruk",
        "bau",
        "macet",
        "antri",
        "penuh",
        "jauh",
        "susah",
        "kurang",
        "sempit",
        "gelap",
        "licin",
        "bahaya",
        "tidak rekomendasi",
        "ga rekomendasi",
        "tidak puas",
        "ga puas",
    ]

    text_series = (
        unlabeled.get("Review_Clean", unlabeled["Review"])  # fallback if Review_Clean missing
        .fillna("")
        .astype(str)
        .str.lower()
    )

    keyword_pattern = r"\\b(?:" + "|".join(re.escape(k) for k in negative_keywords) + r")\\b"
    keyword_hits = text_series.str.count(keyword_pattern)

    rating_score_map = {"1 bintang": 4, "2 bintang": 3, "3 bintang": 2, "4 bintang": 1, "5 bintang": 0}
    rating_score = unlabeled["Rating"].map(rating_score_map).fillna(0)

    unlabeled["Sampling_Score"] = rating_score + keyword_hits.clip(upper=4)

    ranked = unlabeled.sort_values(["Sampling_Score"], ascending=False).copy()
    selected = ranked.head(min(sample_size, len(ranked))).copy()
    selected["Sentiment"] = ""

    out_cols = ["Nama Wisata", "Username", "Review", "Rating", "Sentiment", "Sampling_Score"]
    selected = selected[out_cols]

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    selected.to_csv(output_path, index=False)

    print(f"Rebalance template created: {output_path}")
    print(f"Total reviews to label: {len(selected)}")
    print("\nCandidate rating distribution:")
    print(selected["Rating"].value_counts().sort_index())
    print("\nTip: prioritize rows with higher Sampling_Score first.")

    return selected


def topup_rebalance_template(
    full_csv="data/processed/reviews_cleaned.csv",
    labeled_csv="data/labeled/reviews_labeled.csv",
    existing_rebalance_csv="data/labeled/reviews_rebalance_candidates.csv",
    output_csv="data/labeled/reviews_rebalance_candidates_700.csv",
    target_size=700,
):
    """Top up existing rebalance file until it reaches target_size unique reviews."""
    full_df = pd.read_csv(full_csv)
    labeled_df = pd.read_csv(labeled_csv)
    existing_df = pd.read_csv(existing_rebalance_csv)

    for col in ["Review", "Rating"]:
        if col not in full_df.columns:
            raise KeyError(f"Column '{col}' must exist in {full_csv}")

    if "Review" not in labeled_df.columns or "Review" not in existing_df.columns:
        raise KeyError("Column 'Review' must exist in labeled and existing rebalance CSV")

    existing_df = existing_df.drop_duplicates(subset=["Review"], keep="first").copy()

    excluded_reviews = set(labeled_df["Review"].astype(str)) | set(existing_df["Review"].astype(str))
    pool = full_df[~full_df["Review"].astype(str).isin(excluded_reviews)].copy()

    negative_keywords = [
        "mahal",
        "kotor",
        "kecewa",
        "rusak",
        "buruk",
        "bau",
        "macet",
        "antri",
        "penuh",
        "jauh",
        "susah",
        "kurang",
        "sempit",
        "gelap",
        "licin",
        "bahaya",
        "tidak rekomendasi",
        "ga rekomendasi",
        "tidak puas",
        "ga puas",
    ]

    text_series = pool.get("Review_Clean", pool["Review"]).fillna("").astype(str).str.lower()
    keyword_pattern = r"\\b(?:" + "|".join(re.escape(k) for k in negative_keywords) + r")\\b"
    keyword_hits = text_series.str.count(keyword_pattern)

    rating_score_map = {"1 bintang": 4, "2 bintang": 3, "3 bintang": 2, "4 bintang": 1, "5 bintang": 0}
    rating_score = pool["Rating"].map(rating_score_map).fillna(0)
    pool["Sampling_Score"] = rating_score + keyword_hits.clip(upper=4)

    needed = max(0, target_size - len(existing_df))
    topup_df = pool.sort_values(["Sampling_Score"], ascending=False).head(min(needed, len(pool))).copy()

    if "Sentiment" not in existing_df.columns:
        existing_df["Sentiment"] = ""
    if "Sentiment" not in topup_df.columns:
        topup_df["Sentiment"] = ""

    out_cols = ["Nama Wisata", "Username", "Review", "Rating", "Sentiment", "Sampling_Score"]

    for col in out_cols:
        if col not in existing_df.columns:
            existing_df[col] = "" if col != "Sampling_Score" else 0
        if col not in topup_df.columns:
            topup_df[col] = "" if col != "Sampling_Score" else 0

    final_df = pd.concat([existing_df[out_cols], topup_df[out_cols]], ignore_index=True)
    final_df = final_df.drop_duplicates(subset=["Review"], keep="first")

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_csv(output_path, index=False)

    print(f"Top-up rebalance file saved: {output_path}")
    print(f"Existing rows: {len(existing_df)}")
    print(f"Added rows: {len(topup_df)}")
    print(f"Final rebalance rows: {len(final_df)}")
    print("\nFinal candidate rating distribution:")
    print(final_df["Rating"].value_counts().sort_index())

    return final_df


if __name__ == "__main__":
    create_labeling_template(sample_size=500)