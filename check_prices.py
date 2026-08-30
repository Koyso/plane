"""
Kontrola cien letov Ryanair pre všetky trasy uložené v Supabase.
Spúšťa sa automaticky cez GitHub Actions (pozri .github/workflows/check-prices.yml).
"""

import os
from datetime import datetime

import requests
from ryanair import Ryanair
from supabase import create_client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
api = Ryanair(currency="EUR")


def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    resp = requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": text})
    if not resp.ok:
        print(f"Telegram notifikácia zlyhala: {resp.status_code} {resp.text}")


def main() -> None:
    routes = supabase.table("routes").select("*").execute().data
    print(f"Nájdených trás na kontrolu: {len(routes)}")

    for route in routes:
        origin = route["origin"].upper()
        destination = route["destination"].upper()
        date_from = datetime.strptime(route["date_from"], "%Y-%m-%d").date()
        date_to = datetime.strptime(route["date_to"], "%Y-%m-%d").date()
        target_price = float(route["target_price"])

        try:
            flights = api.get_cheapest_flights(origin, date_from, date_to)
        except Exception as exc:
            print(f"Chyba pri {origin} -> {destination}: {exc}")
            continue

        matching = [f for f in flights if f.destination == destination]
        if not matching:
            print(f"Žiadny let {origin} -> {destination} v danom období.")
            continue

        cheapest = min(matching, key=lambda f: f.price)

        supabase.table("price_history").insert(
            {
                "route_id": route["id"],
                "price": cheapest.price,
                "currency": cheapest.currency,
                "flight_date": cheapest.departureTime.strftime("%Y-%m-%d"),
            }
        ).execute()

        print(f"{origin} -> {destination}: {cheapest.price} {cheapest.currency}")

        if cheapest.price <= target_price:
            send_telegram(
                f"✈️ Nízka cena!\n"
                f"{origin} → {destination}\n"
                f"Cena: {cheapest.price} {cheapest.currency}\n"
                f"Dátum letu: {cheapest.departureTime.strftime('%d.%m.%Y %H:%M')}\n"
                f"Tvoj cieľ: {target_price} EUR"
            )


if __name__ == "__main__":
    main()
