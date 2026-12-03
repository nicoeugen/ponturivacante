"""
PonturiVacanțe.ro — Bot de Auto-Postare pe Canalul de Telegram
Publică automat ofertele noi cu poză HD, descriere formatată HTML și buton inline.

Variabile de mediu necesare (se configurează în GitHub → Settings → Secrets → Actions):
  TELEGRAM_BOT_TOKEN  — token-ul botului creat prin @BotFather
  TELEGRAM_CHAT_ID    — ID-ul sau @username-ul canalului (ex: @ponturivacante_ro)

Testare locală fără trimitere reală:
  python scripts/telegram_autopost.py --dry-run --count 2
"""

import argparse
import html
import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DEALS_FILE = os.path.join(ROOT_DIR, "data", "deals.json")
RO_DEALS_FILE = os.path.join(ROOT_DIR, "data", "romania_deals.json")
POSTED_FILE = os.path.join(ROOT_DIR, "data", "telegram_posted.json")


def clean_photo_url(url):
    if not url:
        return "https://ponturivacante.ro/og-image.jpg"
    if "images.unsplash.com" in url:
        return url.split("?")[0] + "?w=1200"
    return url


def build_caption(item, is_ro=False):
    title = html.escape(item.get("title", ""))
    dest = html.escape(item.get("destination", ""))
    price = item.get("priceTotalPerPerson", 0)
    badge = html.escape(item.get("badge", ""))
    slug = item["slug"]

    if is_ro:
        url = f"https://ponturivacante.ro/romania/{slug}/"
        nights = item.get("minNights", 2)
        region = html.escape(item.get("region", "România"))
        voucher_line = "\n💳 <b>Acceptă carduri și vouchere de vacanță!</b>" if item.get("voucherAccepted") else ""
        caption = (
            f"🇷🇴 <b>{title}</b>\n\n"
            f"✨ {badge}\n"
            f"📍 <b>Locație:</b> {dest} ({region})\n"
            f"🌙 <b>Sejur:</b> {nights} nopți • {html.escape(item.get('capacity', '2 persoane'))}{voucher_line}\n\n"
            f"💶 <b>PREȚ: {price} € / persoană</b>\n\n"
            f"👉 <a href=\"{url}\">Vezi oferta completă și disponibilitatea</a>\n"
            f"#ponturivacante #romania #vacante"
        )
        return caption, url

    url = f"https://ponturivacante.ro/oferta/{slug}/"
    flag = item.get("flag", "✈️")
    dates = html.escape(item.get("dates", ""))
    nights = item.get("nights", 3)
    hotel = html.escape(item.get("hotel", {}).get("name", "Hotel verificat"))
    airline = html.escape(item.get("flight", {}).get("airline", "Zbor direct"))
    origin = html.escape(item.get("originCity", "București"))
    is_car = item.get("transportType") == "car"
    transport_icon = "🚗" if is_car else "✈️"

    caption = (
        f"{flag} <b>{title}</b>\n\n"
        f"✨ {badge}\n"
        f"🗓️ <b>Perioadă:</b> {dates} ({nights} nopți)\n"
        f"{transport_icon} <b>Transport:</b> {airline} (Plecare: {origin})\n"
        f"🏨 <b>Cazare:</b> {hotel}\n\n"
        f"💶 <b>TOTAL: {price} € / persoană</b>\n\n"
        f"👉 <a href=\"{url}\">Rezervă direct fără comisioane de agenție</a>\n"
        f"#ponturivacante #ofertevacante #calatorii"
    )
    return caption, url


def send_telegram_photo(token, chat_id, photo_url, caption, offer_url, price):
    endpoint = f"https://api.telegram.org/bot{token}/sendPhoto"
    payload = {
        "chat_id": chat_id,
        "photo": photo_url,
        "caption": caption,
        "parse_mode": "HTML",
        "reply_markup": {
            "inline_keyboard": [
                [
                    {"text": f"✈️ Vezi Oferta ({price} €)", "url": offer_url},
                    {"text": "🌍 Toate Ofertele", "url": "https://ponturivacante.ro"},
                ]
            ]
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=1, help="Număr maxim de oferte de postat la o rulare")
    parser.add_argument("--dry-run", action="store_true", help="Doar afișează postările fără a trimite pe Telegram")
    args = parser.parse_args()

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

    if not args.dry_run and (not token or not chat_id):
        print(
            "ℹ️ TELEGRAM_BOT_TOKEN sau TELEGRAM_CHAT_ID nu sunt configurate încă în GitHub Secrets.\n"
            "   Pentru activare: GitHub Repo → Settings → Secrets and variables → Actions → New repository secret:\n"
            "   1) TELEGRAM_BOT_TOKEN (de la @BotFather)\n"
            "   2) TELEGRAM_CHAT_ID (ex: @canalul_tau_telegram)\n"
            "   Se sare peste postarea automată în această rulare."
        )
        return

    posted = []
    if os.path.exists(POSTED_FILE):
        try:
            posted = json.load(open(POSTED_FILE, encoding="utf-8"))
        except Exception:
            posted = []

    posted_slugs = {entry["slug"] for entry in posted if isinstance(entry, dict) and "slug" in entry}

    deals = json.load(open(DEALS_FILE, encoding="utf-8"))
    ro_deals = json.load(open(RO_DEALS_FILE, encoding="utf-8"))

    # Intercalăm oferte internaționale (3) și România (1) pentru varietate
    candidates = []
    ro_idx = 0
    for idx, d in enumerate(deals):
        candidates.append((d, False))
        if (idx + 1) % 3 == 0 and ro_idx < len(ro_deals):
            candidates.append((ro_deals[ro_idx], True))
            ro_idx += 1
    while ro_idx < len(ro_deals):
        candidates.append((ro_deals[ro_idx], True))
        ro_idx += 1

    to_post = [(item, is_ro) for item, is_ro in candidates if item["slug"] not in posted_slugs][: args.count]

    if not to_post:
        print("✅ Toate ofertele curente au fost deja postate pe Telegram.")
        return

    sent_count = 0
    for item, is_ro in to_post:
        slug = item["slug"]
        photo = clean_photo_url(item.get("image", ""))
        caption, offer_url = build_caption(item, is_ro=is_ro)
        price = item.get("priceTotalPerPerson", 0)

        if args.dry_run:
            print("=" * 60)
            print(f"[DRY-RUN] Photo: {photo}")
            print(f"[DRY-RUN] Button URL: {offer_url} ({price} €)")
            print(caption)
            sent_count += 1
            continue

        try:
            result = send_telegram_photo(token, chat_id, photo, caption, offer_url, price)
            if result.get("ok"):
                print(f"✅ Postat pe Telegram: {slug} ({price} €)")
                posted.append(
                    {
                        "slug": slug,
                        "postedAt": datetime.now(timezone.utc).isoformat(),
                        "type": "romania" if is_ro else "international",
                    }
                )
                sent_count += 1
            else:
                print(f"❌ Eroare Telegram API pentru {slug}: {result}")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            print(f"❌ HTTP Error {e.code} pentru {slug}: {err_body}")
        except Exception as e:
            print(f"❌ Eroare neașteptată pentru {slug}: {e}")

    if not args.dry_run and sent_count > 0:
        with open(POSTED_FILE, "w", encoding="utf-8") as f:
            json.dump(posted, f, ensure_ascii=False, indent=2)
        print(f"💾 Salvat istoricul în {POSTED_FILE} ({len(posted)} oferte postate în total).")


if __name__ == "__main__":
    main()
