from collections import Counter

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def run_eda(
    input_csv="data/processed/reviews_cleaned.csv",
    output_plot="notebooks/eda_report.png",
    show_plot=False,
):
    df = pd.read_csv(input_csv)

    print("=" * 60)
    print("EXPLORATORY DATA ANALYSIS - BATURRADEN REVIEWS")
    print("=" * 60)

    print("\n1. BASIC STATISTICS")
    print(f"Total reviews: {len(df)}")
    print(f"Wisata yang dianalisis: {df['Nama Wisata'].nunique()}")
    print("\nReviews per wisata:")
    print(df["Nama Wisata"].value_counts())

    print("\n2. RATING DISTRIBUTION")
    print(df["Rating"].value_counts().sort_index())

    df["text_length"] = df["Review"].fillna("").str.len()
    df["word_count"] = df["Review"].fillna("").str.split().str.len()

    print("\n3. TEXT LENGTH ANALYSIS")
    print(f"Average review length: {df['text_length'].mean():.0f} characters")
    print(f"Average word count: {df['word_count'].mean():.0f} words")
    print(f"Min: {df['text_length'].min()}, Max: {df['text_length'].max()}")

    print("\n4. TOP 20 MOST COMMON WORDS")
    preprocessed_series = df["Review_Preprocessed"].fillna("").astype(str)
    all_words = " ".join(preprocessed_series).split()
    word_freq = Counter(all_words)
    for word, count in word_freq.most_common(20):
        print(f"  {word}: {count}")

    print("\n5. MISSING VALUES")
    print(df.isnull().sum())

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    ax1 = axes[0, 0]
    df["Nama Wisata"].value_counts().plot(kind="bar", ax=ax1)
    ax1.set_title("Reviews per Wisata")
    ax1.set_ylabel("Count")
    ax1.tick_params(axis="x", rotation=45)

    ax2 = axes[0, 1]
    df["Rating"].value_counts().sort_index().plot(kind="bar", ax=ax2, color="green")
    ax2.set_title("Rating Distribution")
    ax2.set_ylabel("Count")
    ax2.tick_params(axis="x", rotation=45)

    ax3 = axes[1, 0]
    df["word_count"].hist(bins=30, ax=ax3, edgecolor="black")
    ax3.set_title("Review Word Count Distribution")
    ax3.set_xlabel("Word Count")

    ax4 = axes[1, 1]
    top_words = dict(word_freq.most_common(15))
    ax4.barh(list(top_words.keys())[::-1], list(top_words.values())[::-1], color="#4C72B0")
    ax4.set_title("Top 15 Most Common Words")
    ax4.set_xlabel("Frequency")

    plt.tight_layout()
    plt.savefig(output_plot, dpi=100)
    print(f"\nSaved EDA visualization: {output_plot}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)


if __name__ == "__main__":
    run_eda()