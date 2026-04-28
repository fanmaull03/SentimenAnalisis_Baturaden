from argparse import ArgumentParser
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


def split_labeled_data(
    input_csv: str = "data/labeled/reviews_labeled_final.csv",
    train_csv: str = "data/processed/reviews_train.csv",
    test_csv: str = "data/processed/reviews_test.csv",
    test_size: float = 0.2,
    random_state: int = 42,
):
    df = pd.read_csv(input_csv)

    required_cols = ["Review", "Sentiment"]
    for col in required_cols:
        if col not in df.columns:
            raise KeyError(f"Required column missing: {col}")

    df = df.dropna(subset=["Review", "Sentiment"]).copy()
    df = df[df["Review"].astype(str).str.strip().ne("")]
    df = df[df["Sentiment"].astype(str).str.strip().ne("")]

    if len(df) < 2:
        raise ValueError("Not enough rows after cleaning to create train/test split")

    sentiment_counts = df["Sentiment"].value_counts()

    # Stratified split requires at least 2 samples per class.
    stratify_labels = df["Sentiment"] if sentiment_counts.min() >= 2 else None
    if stratify_labels is None:
        print("Warning: at least one sentiment class has < 2 samples, split without stratify")

    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify_labels,
    )

    train_path = Path(train_csv)
    test_path = Path(test_csv)
    train_path.parent.mkdir(parents=True, exist_ok=True)
    test_path.parent.mkdir(parents=True, exist_ok=True)

    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    print("Train/test split completed")
    print(f"Input rows: {len(df)}")
    print(f"Train rows: {len(train_df)}")
    print(f"Test rows: {len(test_df)}")
    print("\nTrain sentiment distribution:")
    print(train_df["Sentiment"].value_counts())
    print("\nTest sentiment distribution:")
    print(test_df["Sentiment"].value_counts())
    print(f"\nSaved train file: {train_path}")
    print(f"Saved test file: {test_path}")

    return train_df, test_df


def build_parser():
    parser = ArgumentParser(description="Create train/test split for labeled sentiment dataset")
    parser.add_argument("--input", default="data/labeled/reviews_labeled_final.csv", help="Input labeled CSV")
    parser.add_argument("--train", default="data/processed/reviews_train.csv", help="Output train CSV")
    parser.add_argument("--test", default="data/processed/reviews_test.csv", help="Output test CSV")
    parser.add_argument("--test-size", type=float, default=0.2, help="Test split ratio (0-1)")
    parser.add_argument("--random-state", type=int, default=42, help="Random seed")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    split_labeled_data(
        input_csv=args.input,
        train_csv=args.train,
        test_csv=args.test,
        test_size=args.test_size,
        random_state=args.random_state,
    )