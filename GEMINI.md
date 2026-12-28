# Memorie & Reguli Proiect — PonturiVacanțe (`ponturivacante.ro`)

## 1. Arhitectură & Infrastructură Live
* **Domeniu Oficial:** `https://ponturivacante.ro` (achiziționat de la ClausWeb, DNS conectat la Cloudflare: `ophelia.ns.cloudflare.com` & `todd.ns.cloudflare.com`).
* **Hosting & Deployment:** Cloudflare Pages conectat la repository-ul GitHub `https://github.com/nicoeugen/ponturivacante.git` (ramura `main`). Orice `git push` lansează automat un build nou în producție.
* **Stack Tehnologic:** Astro 5.x SSG (Static Site Generation), Tailwind CSS v4, scripturi modulare Python pentru automatizare.
* **Google Search Console & SEO:**
  * Domeniu verificat prin DNS în Google Search Console.
  * `robots.txt` trimite către `https://ponturivacante.ro/sitemap-index.xml`.
  * `sitemap-0.xml` este procesat cu statusul 🟢 **Succes** (77 pagini indexate curat).

---

## 2. Monetizare & Parteneriate de Afiliere
* **Travelpayouts:** Marker ID `801687` integrat în `src/pages/go/[type].astro` (campania Kiwi `p=1524`).
* **Booking.com & Agoda:** Deeplink-uri directe către paginile oficiale ale hotelurilor recomandate și căutări parametrizate cu date exacte.
* **Asigurari.ro (Asigurare Medicală de Călătorie):**
  * Link dedicat de tracking activ pe site:
    `https://www.asigurari.ro/asigurare/travel?_gl=1*sfoi5h*_up*MQ..*_ga*NTU4OTI4MDYxLjE3OTQwMDQ3Mzg.*_ga_E4EBT2LCB9*czE3OTQwMDQ3MzckbzEkZzAkdDE3OTQwMDQ3MzckajYwJGwwJGgyNDkzMzE1ODU.`
  * Integrat în toate paginile de oferte (`/oferta/...`), paginile de croaziere (`/croaziere/...`) și în subsolul global (`Footer.astro`). Se deschide în filă nouă fără intermediari, păstrând parametrii `_gl` și `_ga` intacți.

---

## 3. Motorul Autonom de Actualizare & Descoperire Oferte
* **GitHub Actions Workflow:** `.github/workflows/auto-update-deals.yml`
* **Programare Cron:** Rulează de două ori pe zi la **08:00** și **20:00** (ora României) (`0 6,18 * * *`), plus opțiune de rulare manuală (`workflow_dispatch`).
* **Script:** `scripts/deal_updater.py`
  * **Actualizare tarife live:** Interoghează API-ul oficial Ryanair FarFinder pentru rute din București (OTP) și Cluj-Napoca (CLJ).
  * **Verificare integritate:** Testează disponibilitatea cazărilor pe Booking.com și Agoda.
  * **Descoperire autonomă (`CANDIDATE_BLUEPRINTS`):**
    * Bază de date cu destinații europene de top (Napoli, Malta, Paphos, Catania, Salonic, Tirana, Gdansk, Veneția, Pisa, Madrid, Dublin etc.).
    * Dacă găsește un zbor sub 35€/segment ce nu e încă listat, generează o ofertă completă: date în română, zbor + hotel 3★–4★ (nota 8.5+), 5 comparatoare de zbor (Ryanair, Skyscanner, Google Flights, Kiwi, Momondo), cazare multiplă (Booking, Agoda), 2 date alternative (+7z, +14z) și linkuri de asigurare.
    * Limită de siguranță: adaugă 1 ofertă nouă proaspătă per rulare (2 pe zi).
    * Face automat `git commit` și `git push`, declanșând un build live pe Cloudflare Pages.

---

## 4. Starea Catalogului de Conținut (actualizat 28 Decembrie 2026 — 433 pagini live)
1. **Oferte Internaționale DIY (100% 2027):** 290 pachete active (din care 196 cu plecare din București OTP + plecări din Cluj, Iași, Timișoara, Suceava, Craiova, Sibiu, Bacău).
2. **Cazări de Poveste în România:** 77 locații active (`data/romania_deals.json`) — cabane A-frame, ciubăr, conace, spa termal, litoral & munte (plată și cu Carduri de Vacanță).
3. **Pachete de Croazieră:** 7 croaziere verificate (`data/cruises.json`).
4. **Articole de Blog SEO:** 30 ghiduri detaliate (`data/blog_articles.json`) — 100% cu `FAQPage` JSON-LD, cuprins interactiv și articole înrudite.
5. **Tracking & Redirecționare Mobilă:** GA4 `G-M00STPTRMY`, Travelpayouts `NTk2ODcy.js`, server-side HTTP `302` în `functions/_middleware.js` pentru `/go/hotel/` & `/go/flight/`, banner OG `public/og-image.jpg?v=3` (`1200×630`, `207 KB`).

---

## 5. Reguli de Design & UI
* **Formatare Prețuri & Simbol Euro:** Prețurile și simbolul `€` sunt legate prin spații indivizibile (`&nbsp;€` / `\u00A0€`) și clase `whitespace-nowrap flex-shrink-0 ml-2`, prevenind ruperea simbolului pe rândul următor.
* **Specificare `/pers`:** Toate prețurile de avion și cazare au mențiunea explicită `/pers` pentru transparență totală.
* **Hero Layouts Standardizate:** Paginile principale (Acasă, `/romania/`, `/croaziere/`) au aceeași structură modernă:
  * Înălțime compactă (`pt-5 sm:pt-8 pb-8 sm:pb-12`), lumini ambientale, casetă interactivă cu căutare text live și filtre specifice.
  * Spațiere sigură la grilă (`pt-10 sm:pt-14 pb-16 relative z-20`), fără suprapuneri între text și gradientul albastru închis.
* **Navigație Responsivă:** Meniu hamburger glisant pe mobil și aliniere simetrică pe desktop.
* **Imagini Oferte Noi (OBLIGATORIU Landscape):** Când se adaugă oferte noi în `data/deals.json` / `data/romania_deals.json`, se aleg **doar imagini Unsplash orizontale (`width > height`, ex. `900×600`) și sub `300 KB`**, niciodată poze portret/verticale (`900×1350`), pentru a preveni preview-urile înguste pe WhatsApp.

---

## 6. Standard Oficial pentru Postări WhatsApp, Telegram & Social Media (OBLIGATORIU)

### A. Postare Canal / Grupuri WhatsApp
1. **PRIMUL LINK din mesaj (REGULĂ CRITICĂ):**
   * WhatsApp generează cardul de preview și **blochează lățimea întregii bule de mesaj** după **primul URL** din text.
   * **OBLIGATORIU:** Primul link din postarea WhatsApp trebuie să aibă imagine OG **orizontală (landscape, `width > height`, ex. `900×600` / `900×656`) și `< 300 KB`** (verificată înainte de livrare) — niciodată o ofertă cu poză verticală/portret sau `> 300 KB`!
2. **Plecările din București — MEREU explicite:**
   * Ofertele cu plecare din București (OTP) trebuie puse într-o secțiune dedicată clar etichetată **`🛫 *PLECĂRI DIN BUCUREȘTI (Otopeni — zbor direct + cazare):*`** (sau cu „din București” scris explicit în dreptul fiecăreia). Nu se lasă niciodată fără mențiunea orașului de plecare.
3. **Structură compactă (fără spații goale între oferte):**
   * **1 titlu scurt cu bold** + **1 propoziție introductivă** (cu totalul ofertelor verificate).
   * **3 secțiuni clare**, separate între ele printr-un singur rând gol:
     1. `🛫 *PLECĂRI DIN BUCUREȘTI (Otopeni — zbor direct + cazare):*`
     2. `🛫 *PLECĂRI DIN ȚARĂ (Cluj, Craiova, Sibiu, Suceava, Timișoara, Iași):*`
     3. `🇷🇴 *ROMÂNIA (Carduri de Vacanță):*`
   * **FĂRĂ rânduri goale între ofertele din aceeași secțiune** (pentru afișare curată și compactă pe mobil).
   * Format standard per ofertă (2 linii exacte):
     ```text
     <emoji> *Destinație* (perioadă/detalii scurte) — *XXX€/pers.*
     👉 https://ponturivacante.ro/oferta/.../
     ```
   * Bold WhatsApp valid (`*text*`, fără spațiu imediat după prima sau înaintea ultimei steluțe), preț compact `165€/pers.` (fără spațiu care rupe linia).
   * Dacă aceeași destinație apare cu mai multe plecări regionale (ex. Milano din Craiova/Suceava/Timișoara), se comasează pe un singur rând cu un singur link ca postarea să nu devină prea lungă.
   * **Footer:** `🔎 Toate cele XXX de oferte active (inclusiv XXX din București): https://ponturivacante.ro/`

### B. Postare Canal Telegram
* Text curat fără steluțe `*` (sau cu formatare minimală), bullet-uri `•`, secțiuni clare (**PLECĂRI DIN BUCUREȘTI**, **PLECĂRI DIN ȚARĂ**, **SOARE / SCHI / EXOTICE**, **ROMÂNIA**), menționând explicit orașul de plecare inclusiv pentru București.
* Include toate ofertele noi din lot + link final către `https://ponturivacante.ro/`.

### C. Postări Facebook (Profil Personal)
* Ton simplu, natural și firesc, **fără a dezvălui** că site-ul `ponturivacante.ro` aparține utilizatorului.
