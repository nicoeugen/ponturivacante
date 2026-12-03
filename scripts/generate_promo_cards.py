"""
PonturiVacanțe.ro — Generator Automat de Carduri Vizuale de Promovare
Generează imagini optimizate pentru:
  1. Instagram Story / TikTok / WhatsApp Status (1080 × 1920 px)
  2. Telegram / Facebook / WhatsApp Banner (1200 × 630 px)
  3. Pinterest Pin Vertical (1000 × 1500 px) + CSV programare în masă

Utilizare:
  python scripts/generate_promo_cards.py --limit 12
"""

import argparse
import csv
import io
import json
import os
import re
import textwrap
import urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DEALS_FILE = os.path.join(ROOT_DIR, "data", "deals.json")
RO_DEALS_FILE = os.path.join(ROOT_DIR, "data", "romania_deals.json")
OUT_DIR = os.path.join(ROOT_DIR, "promo_assets")


def strip_emoji(text):
    """Elimină emoji-urile din text pentru randare curată în fonturi TrueType Windows."""
    if not text:
        return ""
    # Păstrează litere latine, diacritice românești, cifre și punctuație uzuală
    cleaned = re.sub(
        r"[^\w\s\.,!?\-–—:/€%★&()+'\"ăâîșțĂÂÎȘȚéèêëàáäöüçñß]", "", text
    )
    return re.sub(r"\s+", " ", cleaned).strip()


def load_font(size, bold=False):
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def download_image(url):
    clean_url = url.split("?")[0] + "?auto=format&fit=crop&w=1400&q=85"
    req = urllib.request.Request(
        clean_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = resp.read()
    return Image.open(io.BytesIO(data)).convert("RGB")


def add_vertical_gradient(img, top_alpha=110, mid_alpha=60, bot_alpha=235):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (10, 15, 30, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h):
        ratio = y / float(h)
        if ratio < 0.35:
            t = ratio / 0.35
            alpha = int(top_alpha * (1 - t) + mid_alpha * t)
        else:
            t = (ratio - 0.35) / 0.65
            alpha = int(mid_alpha * (1 - t) + bot_alpha * (t ** 1.25))
        draw.line([(0, y), (w, y)], fill=(12, 18, 34, alpha))
    return Image.alpha_composite(img.convert("RGBA"), overlay)


def draw_rounded_box(draw, box, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def render_story(bg_img, deal, is_ro=False):
    """1080 × 1920 — Instagram Story / TikTok / WhatsApp Status."""
    W, H = 1080, 1920
    canvas = ImageOps.fit(bg_img, (W, H), method=Image.Resampling.LANCZOS)
    canvas = ImageEnhance.Color(canvas).enhance(1.12)
    canvas = add_vertical_gradient(canvas, top_alpha=145, mid_alpha=45, bot_alpha=242)
    draw = ImageDraw.Draw(canvas)

    f_brand = load_font(34, bold=True)
    f_cat = load_font(32, bold=True)
    f_title = load_font(68, bold=True)
    f_sub = load_font(38, bold=False)
    f_price_big = load_font(112, bold=True)
    f_price_lbl = load_font(34, bold=True)
    f_detail = load_font(36, bold=False)
    f_cta = load_font(40, bold=True)

    # Top brand pill
    draw_rounded_box(draw, (64, 72, 540, 148), 38, fill=(15, 23, 42, 215), outline=(255, 255, 255, 70), width=2)
    draw.text((98, 90), "PONTURIVACANTE.RO", font=f_brand, fill=(255, 255, 255, 255))

    # Category pill
    cat_txt = strip_emoji(deal.get("category", "OFERTĂ VACANȚĂ")).upper()
    cat_bbox = draw.textbbox((0, 0), cat_txt, font=f_cat)
    cat_w = (cat_bbox[2] - cat_bbox[0]) + 60
    draw_rounded_box(draw, (64, 178, 64 + min(cat_w, 950), 248), 35, fill=(225, 29, 72, 235))
    draw.text((94, 192), cat_txt[:34], font=f_cat, fill=(255, 255, 255, 255))

    # Destination title
    dest = strip_emoji(deal.get("destination", deal.get("title", "")))
    wrapped_dest = textwrap.wrap(dest, width=22)[:3]
    y_cursor = 960
    for line in wrapped_dest:
        draw.text((64, y_cursor), line, font=f_title, fill=(255, 255, 255, 255))
        y_cursor += 82

    # Subtitle / Country / Region
    sub_text = (
        f"{deal.get('county', '')}, {deal.get('region', 'România')} • Carduri de Vacanță"
        if is_ro
        else f"{deal.get('country', '')} • Plecare: {deal.get('originCity', 'București')}"
    )
    draw.text((64, y_cursor + 12), strip_emoji(sub_text), font=f_sub, fill=(226, 232, 240, 240))

    # Price card (glassmorphism + emerald/rose accent)
    price = deal.get("priceTotalPerPerson", 0)
    price_y = y_cursor + 90
    draw_rounded_box(draw, (64, price_y, 1016, price_y + 210), 34, fill=(225, 29, 72, 240))
    draw.text((104, price_y + 22), "DE LA DOAR", font=f_price_lbl, fill=(255, 228, 230, 255))
    draw.text((104, price_y + 62), f"{price} €", font=f_price_big, fill=(255, 255, 255, 255))
    draw.text((480, price_y + 92), "/ persoană", font=load_font(44, bold=True), fill=(255, 241, 242, 255))
    inc_txt = "Cazare verificată • Vouchere OK" if is_ro else (
        "Cazare + Transport Propriu" if deal.get("transportType") == "car" else "Zbor dus-întors + Cazare"
    )
    draw.text((480, price_y + 148), inc_txt, font=load_font(30, bold=False), fill=(255, 228, 230, 240))

    # Details bullets
    det_y = price_y + 245
    if is_ro:
        lines = [
            f"Durată: {deal.get('minNights', 2)} nopți ({deal.get('capacity', '2 persoane')})",
            strip_emoji(deal.get("badge", "Cazare verificată în România")),
            "Rezervare directă fără comisioane de agenție",
        ]
    else:
        hotel_name = strip_emoji(deal.get("hotel", {}).get("name", "Hotel 4★"))
        lines = [
            f"Perioadă: {strip_emoji(deal.get('dates', ''))} ({deal.get('nights', 3)} nopți)",
            f"Cazare: {hotel_name[:42]}",
            f"Transport: {strip_emoji(deal.get('flight', {}).get('airline', 'Zbor direct'))}",
        ]
    for l in lines:
        draw.text((70, det_y), f"•  {l}", font=f_detail, fill=(241, 245, 249, 250))
        det_y += 54

    # Bottom CTA pill
    draw_rounded_box(draw, (64, H - 170, 1016, H - 72), 48, fill=(255, 255, 255, 250))
    cta_text = "VEZI OFERTA PE PONTURIVACANTE.RO →"
    cta_box = draw.textbbox((0, 0), cta_text, font=f_cta)
    cta_x = (W - (cta_box[2] - cta_box[0])) // 2
    draw.text((cta_x, H - 144), cta_text, font=f_cta, fill=(15, 23, 42, 255))

    return canvas.convert("RGB")


def render_landscape_card(bg_img, deal, is_ro=False):
    """1200 × 630 — Telegram Channel Photo / Facebook / Open Graph Banner."""
    W, H = 1200, 630
    canvas = ImageOps.fit(bg_img, (W, H), method=Image.Resampling.LANCZOS)
    canvas = ImageEnhance.Color(canvas).enhance(1.10)
    canvas = add_vertical_gradient(canvas, top_alpha=125, mid_alpha=75, bot_alpha=245)
    draw = ImageDraw.Draw(canvas)

    f_brand = load_font(26, bold=True)
    f_cat = load_font(24, bold=True)
    f_title = load_font(52, bold=True)
    f_sub = load_font(28, bold=False)
    f_price = load_font(76, bold=True)
    f_small = load_font(24, bold=True)

    # Top bar: brand left, category right
    draw_rounded_box(draw, (44, 38, 390, 92), 27, fill=(15, 23, 42, 220), outline=(255, 255, 255, 70), width=2)
    draw.text((70, 50), "PONTURIVACANTE.RO", font=f_brand, fill=(255, 255, 255, 255))

    cat_txt = strip_emoji(deal.get("category", "OFERTĂ")).upper()[:28]
    cat_b = draw.textbbox((0, 0), cat_txt, font=f_cat)
    cw = (cat_b[2] - cat_b[0]) + 48
    draw_rounded_box(draw, (W - 44 - cw, 38, W - 44, 92), 27, fill=(225, 29, 72, 235))
    draw.text((W - 44 - cw + 24, 51), cat_txt, font=f_cat, fill=(255, 255, 255, 255))

    # Price badge bottom-right
    price = deal.get("priceTotalPerPerson", 0)
    draw_rounded_box(draw, (W - 350, H - 220, W - 44, H - 44), 28, fill=(225, 29, 72, 245))
    draw.text((W - 320, H - 200), "DE LA DOAR", font=f_small, fill=(255, 228, 230, 255))
    draw.text((W - 320, H - 166), f"{price} €", font=f_price, fill=(255, 255, 255, 255))
    draw.text((W - 320, H - 82), "/ persoană", font=f_small, fill=(255, 241, 242, 255))

    # Destination + details bottom-left
    dest = strip_emoji(deal.get("destination", deal.get("title", "")))
    lines = textwrap.wrap(dest, width=26)[:2]
    ty = H - 235
    for line in lines:
        draw.text((44, ty), line, font=f_title, fill=(255, 255, 255, 255))
        ty += 62

    if is_ro:
        info = f"{deal.get('minNights', 2)} nopți • {deal.get('region', 'România')} • Carduri de Vacanță"
    else:
        hotel_name = strip_emoji(deal.get("hotel", {}).get("name", ""))[:36]
        info = f"{strip_emoji(deal.get('dates', ''))} • {hotel_name}"
    draw.text((44, H - 82), info, font=f_sub, fill=(226, 232, 240, 250))

    return canvas.convert("RGB")


def render_pinterest(bg_img, deal, is_ro=False):
    """1000 × 1500 — Pinterest Vertical Pin (2:3)."""
    W, H = 1000, 1500
    canvas = ImageOps.fit(bg_img, (W, H), method=Image.Resampling.LANCZOS)
    canvas = ImageEnhance.Color(canvas).enhance(1.12)
    canvas = add_vertical_gradient(canvas, top_alpha=130, mid_alpha=50, bot_alpha=240)
    draw = ImageDraw.Draw(canvas)

    f_brand = load_font(30, bold=True)
    f_title = load_font(60, bold=True)
    f_price = load_font(94, bold=True)
    f_sub = load_font(34, bold=False)
    f_cta = load_font(34, bold=True)

    draw_rounded_box(draw, (56, 56, 470, 120), 32, fill=(15, 23, 42, 220))
    draw.text((84, 72), "PONTURIVACANTE.RO", font=f_brand, fill=(255, 255, 255, 255))

    dest = strip_emoji(deal.get("destination", deal.get("title", "")))
    lines = textwrap.wrap(dest, width=24)[:3]
    y = 780
    for line in lines:
        draw.text((56, y), line, font=f_title, fill=(255, 255, 255, 255))
        y += 72

    price = deal.get("priceTotalPerPerson", 0)
    py = y + 36
    draw_rounded_box(draw, (56, py, 944, py + 175), 30, fill=(225, 29, 72, 240))
    draw.text((92, py + 24), f"{price} € / pers", font=f_price, fill=(255, 255, 255, 255))
    sub = "România • Carduri de Vacanță" if is_ro else f"{deal.get('nights', 3)} nopți • {strip_emoji(deal.get('dates', ''))}"
    draw.text((92, py + 124), sub, font=f_sub, fill=(255, 228, 230, 255))

    draw_rounded_box(draw, (56, H - 135, 944, H - 55), 40, fill=(255, 255, 255, 250))
    cta = "SALVEAZĂ PONTUL & VEZI OFERTA PE SITE →"
    cb = draw.textbbox((0, 0), cta, font=f_cta)
    draw.text(((W - (cb[2] - cb[0])) // 2, H - 114), cta, font=f_cta, fill=(15, 23, 42, 255))

    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=12, help="Numărul de oferte recente de procesat")
    args = parser.parse_args()

    story_dir = os.path.join(OUT_DIR, "stories_1080x1920")
    card_dir = os.path.join(OUT_DIR, "cards_1200x630")
    pin_dir = os.path.join(OUT_DIR, "pinterest_1000x1500")
    for d in (story_dir, card_dir, pin_dir):
        os.makedirs(d, exist_ok=True)

    deals = json.load(open(DEALS_FILE, encoding="utf-8"))
    ro_deals = json.load(open(RO_DEALS_FILE, encoding="utf-8"))

    # Selectăm ultimele N oferte (10 internaționale + 2 România)
    int_count = max(1, args.limit - 2)
    selected = [(d, False) for d in deals[:int_count]] + [(r, True) for r in ro_deals[:2]]

    csv_rows = []
    generated = 0
    for item, is_ro in selected:
        slug = item["slug"]
        img_url = item.get("image", "")
        if not img_url:
            continue
        try:
            bg = download_image(img_url)
            story = render_story(bg, item, is_ro=is_ro)
            card = render_landscape_card(bg, item, is_ro=is_ro)
            pin = render_pinterest(bg, item, is_ro=is_ro)

            story_path = os.path.join(story_dir, f"{slug}.jpg")
            card_path = os.path.join(card_dir, f"{slug}.jpg")
            pin_path = os.path.join(pin_dir, f"{slug}.jpg")

            story.save(story_path, "JPEG", quality=88, optimize=True)
            card.save(card_path, "JPEG", quality=88, optimize=True)
            pin.save(pin_path, "JPEG", quality=88, optimize=True)

            live_url = (
                f"https://ponturivacante.ro/romania/{slug}/"
                if is_ro
                else f"https://ponturivacante.ro/oferta/{slug}/"
            )
            csv_rows.append(
                {
                    "title": f"{item['title']} — {item['priceTotalPerPerson']}€/pers",
                    "description": f"{item.get('description', '')} #ponturivacante #vacanteieftine #calatorii",
                    "link": live_url,
                    "board": "Vacanțe România" if is_ro else item.get("category", "Ponturi Vacanțe"),
                    "pin_image_path": pin_path,
                    "story_image_path": story_path,
                    "card_image_path": card_path,
                }
            )
            generated += 1
            print(f"OK [{generated:02d}] {slug} ({item['priceTotalPerPerson']}€)")
        except Exception as e:
            print(f"ERR {slug}: {e}")

    csv_path = os.path.join(OUT_DIR, "pinterest_bulk_schedule.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "title",
                "description",
                "link",
                "board",
                "pin_image_path",
                "story_image_path",
                "card_image_path",
            ],
        )
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"\nGata! Generate {generated * 3} imagini ({generated} Story + {generated} Card + {generated} Pinterest) + CSV in {OUT_DIR}")


if __name__ == "__main__":
    main()
