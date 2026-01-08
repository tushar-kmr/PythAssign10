
import requests
from bs4 import BeautifulSoup
import csv
import os
from datetime import datetime


URL = "https://www.amazon.in/dp/B09TTNF8BT/?coliid=I1L3Q7U8TQHLKS&colid=2SDST00ZG2JP4&ref_=list_c_wl_lv_ov_lig_dp_it&th=1"

# REQUEST HEADERS — makes request appear like a real browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Accept-Language": "en-IN,en;q=0.9"
}

# OUTPUT FILES
DATA_CSV = "data.csv"
PRICE_HISTORY_CSV = "price_history.csv"
IMAGE_FOLDER = "image"

# ────────────────────────────────────────────────────────── #

def fetch_html(url):
    """ get HTML of page from Amazon """
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return response.text

def parse_product(html):
    """ parse name, price, image URL from HTML """
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find(id="productTitle")
    name = title_tag.text.strip() if title_tag else "N/A"

    # PRICE
    price_tag = soup.select_one("#corePrice_feature_div span.a-offscreen")
    price = price_tag.text.strip() if price_tag else "N/A"

    # IMAGE
    img_tag = soup.find(id="landingImage")
    img_url = img_tag.get("src") if img_tag and "src" in img_tag.attrs else None

    return name, price, img_url

def save_data_csv(name, price, img_url):
    """ Append product record to data.csv """
    exists = os.path.exists(DATA_CSV)
    with open(DATA_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["timestamp", "name", "price", "img_url"])
        writer.writerow([datetime.now().isoformat(), name, price, img_url])

def save_price_history(price):
    """ Append price with timestamp """
    exists = os.path.exists(PRICE_HISTORY_CSV)
    with open(PRICE_HISTORY_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["timestamp", "price"])
        writer.writerow([datetime.now().isoformat(), price])

def download_image(img_url):
    """ Download image if present """
    if not img_url:
        print("No image URL found.")
        return None

    os.makedirs(IMAGE_FOLDER, exist_ok=True)
    filename = img_url.split("/")[-1].split("?")[0]
    path = os.path.join(IMAGE_FOLDER, filename)

    with requests.get(img_url, stream=True) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)

    return path

def main():
    html = fetch_html(URL)

    name, price, img_url = parse_product(html)
    print("Product Name:", name)
    print("Price:", price)
    print("Image URL:", img_url)

    save_data_csv(name, price, img_url)
    save_price_history(price)

    image_path = download_image(img_url)
    if image_path:
        print("Image saved to:", image_path)
    else:
        print("Image not downloaded.")

if __name__ == "__main__":
    main()
