from argparse import ArgumentParser
from pathlib import Path
import json

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


def load_split_data(train_csv: str, test_csv: str):
    train_df = pd.read_csv(train_csv)
    test_df = pd.read_csv(test_csv)

    required_cols = ["Review", "Sentiment"]
    for col in required_cols:
        if col not in train_df.columns or col not in test_df.columns:
            raise KeyError(f"Required column missing: {col}")

    train_df = train_df.dropna(subset=["Review", "Sentiment"]).copy()
    test_df = test_df.dropna(subset=["Review", "Sentiment"]).copy()

    train_df["Review"] = train_df["Review"].astype(str).str.strip()
    test_df["Review"] = test_df["Review"].astype(str).str.strip()

    train_df = train_df[train_df["Review"].ne("")]
    test_df = test_df[test_df["Review"].ne("")]

    return train_df, test_df


def train_baseline_model(
    train_csv: str = "data/processed/reviews_train.csv",
    test_csv: str = "data/processed/reviews_test.csv",
    model_output: str = "models/baseline_logreg.joblib",
    vectorizer_output: str = "models/baseline_tfidf.joblib",
    metrics_output: str = "models/baseline_metrics.json",
):
    train_df, test_df = load_split_data(train_csv, test_csv)

    x_train = train_df["Review"]
    y_train = train_df["Sentiment"]
    x_test = test_df["Review"]
    y_test = test_df["Sentiment"]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
    )

    x_train_tfidf = vectorizer.fit_transform(x_train)
    x_test_tfidf = vectorizer.transform(x_test)

    model = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42,
    )
    model.fit(x_train_tfidf, y_train)

    y_pred = model.predict(x_test_tfidf)

    labels = sorted(pd.concat([y_train, y_test]).dropna().unique().tolist())
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, labels=labels, output_dict=True, zero_division=0)
    matrix = confusion_matrix(y_test, y_pred, labels=labels)

    artifacts_dir = Path(model_output).parent
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, model_output)
    joblib.dump(vectorizer, vectorizer_output)

    metrics_payload = {
        "accuracy": accuracy,
        "labels": labels,
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "tfidf_vocab_size": int(len(vectorizer.vocabulary_)),
    }

    metrics_path = Path(metrics_output)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics_payload, indent=2), encoding="utf-8")

    print("Baseline training completed")
    print(f"Train rows: {len(train_df)}")
    print(f"Test rows: {len(test_df)}")
    print(f"TF-IDF vocabulary size: {len(vectorizer.vocabulary_)}")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification report:")
    print(classification_report(y_test, y_pred, labels=labels, zero_division=0))
    print("Confusion matrix (rows=true, cols=pred):")
    print(pd.DataFrame(matrix, index=labels, columns=labels))
    print(f"\nSaved model: {model_output}")
    print(f"Saved vectorizer: {vectorizer_output}")
    print(f"Saved metrics: {metrics_output}")

    return model, vectorizer, metrics_payload


def build_parser():
    parser = ArgumentParser(description="Train baseline sentiment model (TF-IDF + Logistic Regression)")
    parser.add_argument("--train", default="data/processed/reviews_train.csv", help="Train CSV path")
    parser.add_argument("--test", default="data/processed/reviews_test.csv", help="Test CSV path")
    parser.add_argument("--model-out", default="models/baseline_logreg.joblib", help="Model output path")
    parser.add_argument("--vectorizer-out", default="models/baseline_tfidf.joblib", help="Vectorizer output path")
    parser.add_argument("--metrics-out", default="models/baseline_metrics.json", help="Metrics output path")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    train_baseline_model(
        train_csv=args.train,
        test_csv=args.test,
        model_output=args.model_out,
        vectorizer_output=args.vectorizer_out,
        metrics_output=args.metrics_out,
    )