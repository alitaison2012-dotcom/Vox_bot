import json
import os
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://cfc.scenecinemas.com/home"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

response = requests.get(URL, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")

movies = {}
for a in soup.select('a[href*="/movie-details/"]'):
    href = a.get("href")
    name = a.get("title") or a.get_text(strip=True)
    if href and name:
        movies[href] = name

print("لقيت", len(movies), "فيلم")

if not movies:
    sys.exit("مفيش أفلام اتقرأت")

if os.path.exists(FILE):
    with open(FILE, "r", encoding="utf-8") as f:
        seen = set(json.load(f))
else:
    seen = None

if seen is not None:
    for href in movies.keys() - seen:
        full_url = urljoin(URL, href)
        text = f"فيلم جديد نزل: {movies[href]}\n{full_url}"
        tg_res = requests.get(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            params={"chat_id": CHAT_ID, "text": text},
            timeout=20,
        )
        tg_res.raise_for_status()

updated_seen = sorted((seen or set()) | set(movies.keys()))
with open(FILE, "w", encoding="utf-8") as f:
    json.dump(updated_seen, f, ensure_ascii=False, indent=2)
