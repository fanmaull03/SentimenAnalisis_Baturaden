from pathlib import Path

import pandas as pd


LABEL_MAP = {
    "positive": "Positive",
    "positif": "Positive",
    "negative": "Negative",
    "negatif": "Negative",
    "neutral": "Neutral",
    "netral": "Neutral",
}


def normalize_label(value):
    if pd.isna(value):
        return ""
    text = str(value).strip().lower()
    return LABEL_MAP.get(text, "")


def validate_and_merge_labels(
    labeled_csv="data/labeled/reviews_labeled.csv",
    rebalance_csv="data/labeled/reviews_rebalance_candidates_700.csv",
    output_csv="data/labeled/reviews_labeled_final.csv",
    invalid_csv="data/labeled/reviews_label_issues.csv",
):
    df_main = pd.read_csv(labeled_csv)
    df_rebalance = pd.read_csv(rebalance_csv)

    required_cols = ["Nama Wisata", "Username", "Review", "Rating", "Sentiment"]
    for col in required_cols:
        if col not in df_main.columns or col not in df_rebalance.columns:
            raise KeyError(f"Required column missing: {col}")

    df_main = df_main[required_cols].copy()
    df_rebalance = df_rebalance[required_cols].copy()
    df_main["Source"] = "main"
    df_rebalance["Source"] = "rebalance"

    combined = pd.concat([df_main, df_rebalance], ignore_index=True)
    combined["Sentiment_Raw"] = combined["Sentiment"]
    combined["Sentiment"] = combined["Sentiment"].apply(normalize_label)

    invalid_mask = combined["Sentiment"].eq("")
    issues = combined[invalid_mask].copy()

    valid = combined[~invalid_mask].copy()
    valid["_sentiment_priority"] = valid["Sentiment"].map({"Negative": 3, "Neutral": 2, "Positive": 1})

    # Keep one row per exact review text; prioritize non-positive labels if duplicated.
    valid = valid.sort_values(["Review", "_sentiment_priority"], ascending=[True, False])
    valid = valid.drop_duplicates(subset=["Review"], keep="first")
    valid = valid.drop(columns=["_sentiment_priority"])

    output_path = Path(output_csv)
    issues_path = Path(invalid_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    valid.to_csv(output_path, index=False)
    issues.to_csv(issues_path, index=False)

    print("Validation and merge completed")
    print(f"Input rows (combined): {len(combined)}")
    print(f"Valid rows (after normalization): {len(valid)}")
    print(f"Issue rows (missing/invalid label): {len(issues)}")
    print("\nFinal sentiment distribution:")
    print(valid["Sentiment"].value_counts())
    print("\nFinal sentiment ratio (%):")
    print((valid["Sentiment"].value_counts(normalize=True) * 100).round(2))
    print(f"\nSaved final labeled file: {output_path}")
    print(f"Saved issue file: {issues_path}")

    return valid, issues


if __name__ == "__main__":
    validate_and_merge_labels()