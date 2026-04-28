import re
from pathlib import Path

import nltk
import pandas as pd
from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory


class TextPreprocessor:
    def __init__(self):
        self.stemmer = StemmerFactory().create_stemmer()
        self.stop_words = self._load_stopwords()

    def _load_stopwords(self):
        try:
            return set(stopwords.words("indonesian"))
        except LookupError:
            nltk.download("stopwords", quiet=True)
            return set(stopwords.words("indonesian"))

    def clean_text(self, text):
        """Basic cleaning: lowercase, remove URLs, emails, and extra spaces."""
        if not isinstance(text, str):
            return ""

        text = text.lower()
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def preprocess_text(self, text):
        """Full preprocessing: clean + tokenize + remove stopwords + stem."""
        text = self.clean_text(text)
        tokens = text.split()
        tokens = [t for t in tokens if t not in self.stop_words and len(t) > 2]
        tokens = [self.stemmer.stem(t) for t in tokens]
        return " ".join(tokens)


def preprocess_reviews(
    input_csv="data/raw/ulasan_all_wisata.csv",
    output_csv="data/processed/reviews_cleaned.csv",
):
    """Load raw reviews, preprocess, and save as CSV."""
    print(f"Loading: {input_csv}")
    df = pd.read_csv(input_csv)

    print(f"Total reviews: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")

    if "Review" not in df.columns:
        raise KeyError("Column 'Review' not found in input CSV")

    processor = TextPreprocessor()

    df["Review_Clean"] = df["Review"].apply(processor.clean_text)
    df["Review_Preprocessed"] = df["Review"].apply(processor.preprocess_text)

    df = df[df["Review_Preprocessed"].str.split().str.len() >= 5]
    df = df.drop_duplicates(subset=["Review"], keep="first")

    print(f"After cleaning: {len(df)} reviews")

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")
    return df


if __name__ == "__main__":
    cleaned_df = preprocess_reviews()
    print("\nSample preprocessed reviews:")
    print(cleaned_df[["Nama Wisata", "Review", "Review_Clean", "Review_Preprocessed"]].head(3))