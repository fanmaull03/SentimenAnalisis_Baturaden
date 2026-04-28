import time
from pathlib import Path
from urllib.parse import unquote, urlparse

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains


def scrape_single_wisata(
    maps_url: str = "https://maps.app.goo.gl/24uin2xATTTjS52t9",
    output_csv: str = "data/raw/ulasan_lokawisata_baturraden.csv",
    max_reviews: int = 50,
) -> pd.DataFrame:
    """Scrape ulasan Google Maps untuk 1 wisata (versi sederhana berbasis Selenium)."""

    # 1) Set browser language ke Indonesia
    options = Options()
    options.add_argument("--lang=id")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=options)

    try:
        def extract_place_name() -> str:
            # Coba beberapa selector heading Google Maps.
            selectors = [
                (By.CLASS_NAME, "DUwDVF"),
                (By.CSS_SELECTOR, "h1.DUwDVF"),
                (By.CSS_SELECTOR, "h1"),
            ]
            for by, selector in selectors:
                try:
                    text = driver.find_element(by, selector).text.strip()
                    if text:
                        return text
                except Exception:
                    continue

            # Fallback dari title browser: "<nama> - Google Maps"
            try:
                title = (driver.title or "").strip()
                if title and " - Google Maps" in title:
                    return title.replace(" - Google Maps", "").strip()
            except Exception:
                pass

            # Fallback dari URL /place/<nama>/
            try:
                path = urlparse(driver.current_url).path
                parts = [p for p in path.split("/") if p]
                if "place" in parts:
                    idx = parts.index("place")
                    if idx + 1 < len(parts):
                        slug = unquote(parts[idx + 1]).replace("+", " ").strip()
                        if slug:
                            return slug
            except Exception:
                pass

            return "Unknown"

        # 2) Buka URL wisata
        driver.get(maps_url)
        time.sleep(5)

        # 3) Ambil nama tempat
        nama_tempat = extract_place_name()

        def click_reviews_tab() -> None:
            # Prioritas 1: tab ulasan tempat
            candidates = driver.find_elements(
                By.XPATH,
                "//button[contains(@aria-label, 'Ulasan untuk') or contains(@aria-label, 'Reviews for') or normalize-space()='Ulasan' or normalize-space()='Reviews']",
            )
            for btn in candidates:
                try:
                    btn.click()
                    time.sleep(2)
                    return
                except Exception:
                    try:
                        driver.execute_script("arguments[0].click();", btn)
                        time.sleep(2)
                        return
                    except Exception:
                        continue

            # Prioritas 2: chip rating yang berisi jumlah ulasan
            rating_chips = driver.find_elements(
                By.XPATH,
                "//span[@role='img' and (contains(@aria-label, 'ulasan') or contains(@aria-label, 'Ulasan') or contains(@aria-label, 'reviews') or contains(@aria-label, 'Reviews'))]",
            )
            for chip in rating_chips:
                try:
                    driver.execute_script("arguments[0].click();", chip)
                    time.sleep(2)
                    return
                except Exception:
                    continue

            # Prioritas 3: tombol generic (lewati tulis ulasan)
            generic = driver.find_elements(
                By.XPATH,
                "//button[contains(@aria-label, 'ulasan') or contains(@aria-label, 'review') or contains(text(), 'Ulasan') or contains(text(), 'Reviews')]",
            )
            for btn in generic:
                aria = (btn.get_attribute("aria-label") or "").lower()
                if "tulis" in aria or "write" in aria:
                    continue
                try:
                    btn.click()
                    time.sleep(2)
                    return
                except Exception:
                    try:
                        driver.execute_script("arguments[0].click();", btn)
                        time.sleep(2)
                        return
                    except Exception:
                        continue

        def expand_more_buttons() -> None:
            try:
                buttons_more = driver.find_elements(
                    By.XPATH,
                    "//button[contains(text(), 'Lainnya') or contains(text(), 'More')]",
                )
                for btn in buttons_more:
                    try:
                        btn.click()
                    except Exception:
                        try:
                            driver.execute_script("arguments[0].click();", btn)
                        except Exception:
                            continue
            except Exception:
                pass

        def find_review_cards():
            selectors = [
                "div.jftiEf.fontBodyMedium",
                "div[data-review-id]",
                "div.jJc9Ad",
                ".jJc8Def",
            ]
            for selector in selectors:
                cards = driver.find_elements(By.CSS_SELECTOR, selector)
                if cards:
                    return cards
            return []

        def open_reviews_url_mode() -> None:
            # Beberapa place page tidak langsung menampilkan panel ulasan.
            # Fallback ini memaksa mode reviews dengan suffix /reviews.
            current = driver.current_url.split("?")[0].rstrip("/")
            if "/reviews" not in current:
                driver.get(current + "/reviews")
                time.sleep(5)

        def find_scroll_panel():
            selectors = [
                "div.m6QErb.DxyBCb.kA9KIf.dS8AEf",
                "div[role='feed']",
                "div[aria-label*='Ulasan']",
                "div[aria-label*='Reviews']",
            ]
            for selector in selectors:
                panels = driver.find_elements(By.CSS_SELECTOR, selector)
                if panels:
                    return panels[0]
            return None

        # 4) Buka panel ulasan
        click_reviews_tab()

        # Fallback: jika belum ada card ulasan, pakai mode URL /reviews
        if not find_review_cards():
            open_reviews_url_mode()
            click_reviews_tab()

        # 5) Inisialisasi variabel
        review_list = []
        seen = set()

        # 6) Auto-scroll panel ulasan sambil kumpulkan card
        panel = find_scroll_panel()
        actions = ActionChains(driver)

        # Sesuaikan jumlah putaran scroll dengan target review.
        max_scroll_rounds = max(40, int(max_reviews * 0.6))
        stable_rounds = 0
        last_count = 0
        for _ in range(max_scroll_rounds):
            expand_more_buttons()
            reviews_elements = find_review_cards()

            if len(reviews_elements) >= max_reviews:
                break

            if len(reviews_elements) == last_count:
                stable_rounds += 1
            else:
                stable_rounds = 0
                last_count = len(reviews_elements)

            # Jangan berhenti terlalu cepat karena Maps sering load bertahap.
            if stable_rounds >= 10 and len(reviews_elements) >= min(150, max_reviews):
                break

            if panel is not None:
                try:
                    actions.move_to_element(panel).perform()
                    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", panel)
                    driver.execute_script("arguments[0].scrollBy(0, 1200)", panel)
                except Exception:
                    driver.execute_script("window.scrollBy(0, 1200)")
            else:
                driver.execute_script("window.scrollBy(0, 1200)")

            time.sleep(1.5)

        # 7) Looping ambil maksimal N ulasan
        reviews_elements = find_review_cards()
        for elemen in reviews_elements[:max_reviews]:
            try:
                username = elemen.find_element(By.CLASS_NAME, "d4r55").text or "NaN"
            except Exception:
                username = "NaN"

            try:
                review_text = elemen.find_element(By.CLASS_NAME, "wiI7pd").text
            except Exception:
                continue

            try:
                rating = elemen.find_element(By.CLASS_NAME, "kvMYJc").get_attribute("aria-label") or "NaN"
            except Exception:
                rating = "NaN"

            uniq_key = (username, review_text)
            if uniq_key in seen:
                continue
            seen.add(uniq_key)

            review_list.append(
                {
                    "Nama Wisata": nama_tempat,
                    "Username": username,
                    "Review": review_text,
                    "Rating": rating,
                }
            )

        # 9) Simpan ke CSV sesuai struktur proyek
        df = pd.DataFrame(review_list)
        output_path = Path(output_csv)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

        print(f"{len(df)} ulasan berhasil disimpan ke {output_path}")
        return df

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_single_wisata()
