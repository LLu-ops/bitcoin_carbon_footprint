import os
import requests
import pandas as pd
from bs4 import BeautifulSoup

os.makedirs("data", exist_ok=True)

CBECI_BASE = "https://ccaf.io/cbnsi/cbeci"

def fetch_csv_from_page(page_url, link_text_contains="Download"):
    print("Fetching page:", page_url)
    r = requests.get(page_url)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    # find all links
    for a in soup.find_all("a", href=True):
        href = a['href']
        txt = a.get_text().strip()
        if link_text_contains.lower() in txt.lower() or href.lower().endswith(".csv"):
            csv_url = href if href.startswith("http") else (CBECI_BASE + href)
            print("Found CSV link:", csv_url)
            resp = requests.get(csv_url)
            resp.raise_for_status()
            return resp.content
    raise ValueError("CSV link not found on page " + page_url)

def download_cbeci_electricity():
    # The main Index page might contain a CSV link
    content = fetch_csv_from_page(CBECI_BASE)
    with open("data/cbeci_electricity.csv", "wb") as f:
        f.write(content)
    print("Saved electricity index")

def download_cbeci_mining_map():
    url = CBECI_BASE + "/mining_map"
    content = fetch_csv_from_page(url)
    with open("data/cbeci_mining_map.csv", "wb") as f:
        f.write(content)
    print("Saved mining map")

def attempt_github_mirror():
    mirror_url = "https://raw.githubusercontent.com/sunshineluyao/CBECI/master/BEC.csv"
    print("Trying mirror:", mirror_url)
    r = requests.get(mirror_url)
    r.raise_for_status()
    with open("data/cbeci_electricity_mirror.csv", "wb") as f:
        f.write(r.content)
    print("Saved mirror electricity data")
    # same for hashrate
    mirror2 = "https://raw.githubusercontent.com/sunshineluyao/CBECI/master/Hashrate.csv"
    print("Trying mirror:", mirror2)
    r2 = requests.get(mirror2)
    r2.raise_for_status()
    with open("data/cbeci_hashrate_mirror.csv", "wb") as f:
        f.write(r2.content)
    print("Saved mirror hashrate data")

if __name__ == "__main__":
    try:
        download_cbeci_electricity()
    except Exception as e:
        print("Failed to download via website, fallback to mirror:", e)
        attempt_github_mirror()
    try:
        download_cbeci_mining_map()
    except Exception as e:
        print("Failed to download mining map:", e)
