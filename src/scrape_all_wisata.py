from pathlib import Path
from datetime import datetime

import pandas as pd

from google_maps_scraper import scrape_single_wisata
from wisata_list import WISATA_LIST


def sanitize_filename(name: str) -> str:
    return (
        name.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
    )


def scrape_all_wisata(reviews_per_wisata: int = 700) -> pd.DataFrame:
    """Scrape semua wisata pada WISATA_LIST dan gabungkan hasilnya."""

    raw_dir = Path("data/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)

    all_frames = []
    summary_rows = []

    total_target = reviews_per_wisata * len(WISATA_LIST)
    print(f"Mulai scraping {len(WISATA_LIST)} wisata")
    print(f"Target total review: sekitar {total_target}")

    for idx, (wisata_key, wisata_data) in enumerate(WISATA_LIST.items(), start=1):
        wisata_name = wisata_data["name"]
        maps_url = wisata_data["google_maps_url"]

        out_file = raw_dir / f"ulasan_{sanitize_filename(wisata_key)}.csv"

        print("=" * 80)
        print(f"[{idx}/{len(WISATA_LIST)}] Scraping: {wisata_name}")
        print(f"URL: {maps_url}")
        print(f"Target review wisata ini: {reviews_per_wisata}")

        try:
            df = scrape_single_wisata(
                maps_url=maps_url,
                output_csv=str(out_file),
                max_reviews=reviews_per_wisata,
            )
            df["Wisata Key"] = wisata_key
            df["Scrape Time"] = datetime.now().isoformat()

            count = len(df)
            all_frames.append(df)

            summary_rows.append(
                {
                    "wisata_key": wisata_key,
                    "nama_wisata": wisata_name,
                    "reviews_collected": count,
                    "output_file": str(out_file).replace("\\", "/"),
                    "status": "ok",
                }
            )

            print(f"Selesai: {count} review")

        except Exception as exc:
            summary_rows.append(
                {
                    "wisata_key": wisata_key,
                    "nama_wisata": wisata_name,
                    "reviews_collected": 0,
                    "output_file": str(out_file).replace("\\", "/"),
                    "status": f"error: {exc}",
                }
            )
            print(f"Gagal scraping {wisata_name}: {exc}")

    print("=" * 80)

    if all_frames:
        final_df = pd.concat(all_frames, ignore_index=True)
    else:
        final_df = pd.DataFrame(columns=["Nama Wisata", "Username", "Review", "Rating", "Wisata Key", "Scrape Time"])

    combined_file = raw_dir / "ulasan_all_wisata.csv"
    final_df.to_csv(combined_file, index=False)

    summary_df = pd.DataFrame(summary_rows)
    summary_file = raw_dir / "ulasan_all_wisata_summary.csv"
    summary_df.to_csv(summary_file, index=False)

    print(f"Total review terkumpul: {len(final_df)}")
    print(f"File gabungan: {combined_file}")
    print(f"File ringkasan: {summary_file}")

    return final_df


if __name__ == "__main__":
    # Target 3000-5000 review total => default 700 x 7 = 4900
    scrape_all_wisata(reviews_per_wisata=700)
