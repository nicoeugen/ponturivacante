"""
PonturiVacanțe.ro — IndexNow Instant Search Engine Ping
Trimite cele mai noi URL-uri (oferte, România, pagini SEO, articole blog) către
API-ul oficial IndexNow (Bing, Yandex, Seznam, Naver) pentru indexare rapidă.

Utilizare:
  python scripts/ping_indexnow.py
"""

import json
import os
import sys
import urllib.request
import urllib.error

sys.stdout.reconfigure(encoding="utf-8")

HOST = "ponturivacante.ro"
KEY = "pv2026indexnow8f9a3b7c4d2e1a6b9c0d"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))


def collect_urls():
    urls = [
        f"https://{HOST}/",
        f"https://{HOST}/oferte-sub-200-euro/",
        f"https://{HOST}/carduri-de-vacanta/",
        f"https://{HOST}/paste-2027/",
        f"https://{HOST}/romania/",
        f"https://{HOST}/blog/",
        f"https://{HOST}/categorie/targuri-craciun/",
        f"https://{HOST}/categorie/revelion/",
        f"https://{HOST}/categorie/schi/",
        f"https://{HOST}/categorie/exotice/",
    ]

    deals = json.load(open(os.path.join(ROOT_DIR, "data", "deals.json"), encoding="utf-8"))
    for d in deals[:30]:
        urls.append(f"https://{HOST}/oferta/{d['slug']}/")

    ro_deals = json.load(open(os.path.join(ROOT_DIR, "data", "romania_deals.json"), encoding="utf-8"))
    for r in ro_deals[:15]:
        urls.append(f"https://{HOST}/romania/{r['slug']}/")

    blogs = json.load(open(os.path.join(ROOT_DIR, "data", "blog_articles.json"), encoding="utf-8"))
    for b in blogs[:10]:
        urls.append(f"https://{HOST}/blog/{b['slug']}/")

    return list(dict.fromkeys(urls))


def main():
    url_list = collect_urls()
    payload = {
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": url_list,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/IndexNow",
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"✅ IndexNow Ping reușit! HTTP {resp.status} — {len(url_list)} URL-uri trimise spre indexare.")
    except urllib.error.HTTPError as e:
        print(f"⚠️ IndexNow răspuns HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"⚠️ Nu s-a putut contacta IndexNow: {e}")


if __name__ == "__main__":
    main()
