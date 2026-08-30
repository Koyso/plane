# Bot na sledovanie cien letov Ryanair

Sleduje ceny letov Ryanair na trasách, ktoré si zadáš cez webové rozhranie.
Každé 2 hodiny skontroluje ceny a keď niektorá klesne pod tvoju cieľovú sumu,
pošle ti správu na Telegram.

**Ako to funguje:**
- `index.html` — webová stránka, kde pridávaš/mažeš trasy a vidíš históriu cien
- `check_prices.py` — skript, ktorý kontroluje ceny cez Ryanair a zapisuje ich do databázy
- Supabase — bezplatná databáza, kde sú uložené trasy a história cien
- GitHub Actions — spúšťa `check_prices.py` automaticky každé 2 hodiny, zadarmo
- Telegram bot — posiela ti upozornenia

Všetko beží zadarmo (osobné použitie).

---

## Krok 1 — Supabase (databáza)

1. Choď na [supabase.com](https://supabase.com), zaregistruj sa (zadarmo) a vytvor nový projekt.
2. V projekte otvor **SQL Editor** → **New query**, vlož obsah súboru
   `supabase-schema.sql` z tohto projektu a klikni **Run**. Vytvoria sa tabuľky
   `routes` a `price_history`.
3. Choď do **Project Settings → API**. Budeš potrebovať dve hodnoty:
   - **Project URL** (napr. `https://xxxxx.supabase.co`)
   - **anon public** kľúč (dlhý reťazec)

Tieto dve hodnoty použiješ v krokoch 3 aj 4.

---

## Krok 2 — Telegram bot

1. V Telegrame nájdi **@BotFather**, napíš mu `/newbot` a postupuj podľa pokynov.
   Na konci dostaneš **token bota** (vyzerá ako `123456789:ABCdefGhIJK...`).
2. Napíš svojmu novému botovi akúkoľvek správu (napr. "ahoj"), nech ťa "pozná".
3. Zisti svoje **chat ID** — v prehliadači otvor (nahraď TOKEN svojím tokenom):
   `https://api.telegram.org/botTOKEN/getUpdates`
   V odpovedi nájdeš `"chat":{"id": 123456789, ...}` — toto číslo je tvoje chat ID.

---

## Krok 3 — GitHub repozitár

1. Vytvor si nový repozitár na GitHube a nahraj doň všetky súbory z tohto projektu
   (zachovaj priečinok `.github/workflows/`).
2. V repozitári choď do **Settings → Secrets and variables → Actions** a pridaj
   4 secrets (Repository secrets):
   - `SUPABASE_URL` — Project URL zo Supabase
   - `SUPABASE_KEY` — anon public kľúč zo Supabase
   - `TELEGRAM_BOT_TOKEN` — token bota
   - `TELEGRAM_CHAT_ID` — tvoje chat ID
3. Tým je automatická kontrola cien hotová — GitHub Actions ju spustí podľa
   plánu v `.github/workflows/check-prices.yml` (každé 2 hodiny). Vieš ju
   spustiť aj ručne v záložke **Actions** tlačidlom "Run workflow", aby si
   hneď videl, či všetko funguje.

---

## Krok 4 — Webová stránka (GitHub Pages)

1. Otvor `index.html` a na začiatku `<script>` sekcie doplň:
   ```js
   const SUPABASE_URL = "https://xxxxx.supabase.co";
   const SUPABASE_ANON_KEY = "tvoj-anon-kluc";
   ```
   (rovnaké hodnoty ako v kroku 1 — je v poriadku, že sú viditeľné vo webe,
   `anon` kľúč je na to určený).
2. Ulož a nahraj zmenu do repozitára.
3. V repozitári choď do **Settings → Pages**, ako zdroj vyber vetvu `main`
   a priečinok `/ (root)`. Po chvíli ti GitHub Pages dá odkaz na tvoju stránku
   (napr. `https://tvoje-meno.github.io/nazov-repa/`).

---

## Ako pridať trasu

Na stránke zadaj:
- **Odkiaľ / Kam** — 3-písmenový kód letiska (napr. `BTS` = Bratislava,
  `STN` = Londýn Stansted, `BGY` = Miláno Bergamo). Kódy nájdeš napr. na
  [ryanair.com](https://www.ryanair.com) pri výbere letiska.
- **Obdobie** — v akom rozmedzí dátumov ťa zaujíma najlacnejší let.
- **Cieľová cena** — keď cena klesne na túto sumu alebo nižšie, prídeš o tom
  vedieť na Telegram.

Prvé ceny sa objavia po najbližšom spustení GitHub Actions (do 2 hodín, alebo
hneď, ak ho spustíš ručne).

---

## Poznámka k bezpečnosti

Ryanair rozhranie, ktoré skript používa (cez knižnicu `ryanair-py`), je
neoficiálne — je to to isté API, ktoré používa ich vlastný web, len bez
potreby kľúča. Je zadarmo a spoľahlivé pre osobné použitie, ale Ryanair ho
môže kedykoľvek zmeniť. Ak by sa raz prestali dáta aktualizovať, najprv skontroluj
záložku **Actions** v repozitári, či workflow beží bez chyby.

Databáza (Supabase) je nastavená s verejným prístupom na čítanie aj zápis,
aby sa k nej vedela pripojiť aj samotná webstránka bez prihlasovania. Preto
neposielaj odkaz na svoju stránku cudzím ľuďom.
