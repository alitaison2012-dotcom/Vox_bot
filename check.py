import json
import os
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://egy.voxcinemas.com/ar/showtimes/city-centre-almaza"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen_vox_almaza.json"

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
}

response = requests.get(URL, timeout=20, headers=headers)
print("status:", response.status_code, "final_url:", response.url)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

movies = {}
for a in soup.select('a[href*="/movies/"]'):
    href = a.get("href")
    name = (a.get("title") or a.get_text(" ", strip=True) or "").strip()
    if href and name and "/movies/whatson" not in href and "/movies/comingsoon" not in href:
        movies[href] = name

print("لقيت", len(movies), "فيلم")

if not movies:
    sys.exit("مفيش أفلام اتقرأت من صفحة ڤوكس (غالباً محتاجة متصفح/Playwright أو API)")

if os.path.exists(FILE):
    with open(FILE, "r", encoding="utf-8") as f:
        seen = set(json.load(f))
else:
    seen = None

if seen is not None:
    for href in sorted(movies.keys() - seen):
        full_url = urljoin(URL, href)
        text = f"فيلم جديد في ڤوكس ألماظة: {movies[href]}\n{full_url}"
        tg_res = requests.get(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            params={"chat_id": CHAT_ID, "text": text},
            timeout=20,
        )
        tg_res.raise_for_status()

updated_seen = sorted((seen or set()) | set(movies.keys()))
with open(FILE, "w", encoding="utf-8") as f:
    json.dump(updated_seen, f, ensure_ascii=False, indent=2)
