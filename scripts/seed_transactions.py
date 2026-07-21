"""
Seed script for generating mock institutional FX transactions.
Run any time you want to add a batch of realistic transactions to staging.transactions.
Each run generates fresh unique transactions. Safe to re-run — ON CONFLICT DO NOTHING
skips any ID that already exists (extremely unlikely with UUID-based IDs).
"""

import os
import uuid
import random
import psycopg2
from datetime import date, timedelta
from dotenv import load_dotenv
from psycopg2.extras import execute_batch

load_dotenv()

DB_CONFIG = {
    "host":     os.getenv("DB_HOST"),
    "port":     os.getenv("DB_PORT", "5432"),
    "dbname":   os.getenv("DB_NAME"),
    "user":     os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

COUNTERPARTIES = [
    "Apex Capital", "Meridian Bank", "Northern Trust", "Sovereign Partners",
    "Helix Financial", "Atlas Trading", "Crestview Asset Management",
    "Pinnacle Investments", "Sterling Partners", "Vantage Financial",
    "Horizon Capital", "Redwood Asset Management",
]

# All currencies covered by Frankfurter with USD as base.
# Weighted so common currencies appear more often than exotic ones —
# this naturally produces occasional missing-rate transactions for less
# frequently updated pairs without relying on unsupported currencies.
CURRENCIES = [
    # Common — high weight
    "EUR", "EUR", "EUR",
    "GBP", "GBP", "GBP",
    "JPY", "JPY", "JPY",
    "CHF", "CHF",
    "CAD", "CAD",
    "AUD", "AUD",
    # Secondary
    "NZD", "SEK", "NOK", "DKK", "SGD", "HKD",
    # Less common
    "PLN", "CZK", "HUF", "MXN", "ZAR", "TRY", "INR", "KRW", "BRL",
]

AMOUNT_RANGES = {
    "EUR": (5_000,      500_000),
    "GBP": (5_000,      500_000),
    "JPY": (500_000,  50_000_000),
    "CHF": (5_000,      500_000),
    "CAD": (10_000,     750_000),
    "AUD": (10_000,     750_000),
    "NZD": (10_000,     500_000),
    "SEK": (50_000,   5_000_000),
    "NOK": (50_000,   5_000_000),
    "DKK": (50_000,   5_000_000),
    "SGD": (10_000,     500_000),
    "HKD": (50_000,   5_000_000),
    "PLN": (20_000,   2_000_000),
    "CZK": (100_000, 10_000_000),
    "HUF": (1_000_000, 100_000_000),
    "MXN": (100_000,  10_000_000),
    "ZAR": (100_000,  10_000_000),
    "TRY": (100_000,  10_000_000),
    "INR": (500_000,  50_000_000),
    "KRW": (5_000_000, 500_000_000),
    "BRL": (25_000,   2_500_000),
}


def generate_transactions(n=40, daily=False) -> list[tuple]:
    today = date.today()
    rows = []

    for _ in range(n):
        currency     = random.choice(CURRENCIES)
        low, high    = AMOUNT_RANGES[currency]
        amount       = round(random.uniform(low, high), 2)
        counterparty = random.choice(COUNTERPARTIES)
        tx_id        = f"TXN-{uuid.uuid4().hex[:8].upper()}"

        if daily:
            # Daily mode — simulate new business being booked today
            trade_date = today
            status     = "OPEN"
        else:
            # Bulk mode — spread across last 60 days with mixed statuses
            days_ago   = random.randint(1, 60)
            trade_date = today - timedelta(days=days_ago)
            if days_ago > 30:
                status = random.choices(["OPEN", "SETTLED"], weights=[40, 60])[0]
            else:
                status = random.choices(["OPEN", "SETTLED"], weights=[85, 15])[0]

        rows.append((tx_id, amount, currency, trade_date, counterparty, status))

    return rows


def seed(rows: list[tuple]) -> None:
    with psycopg2.connect(**DB_CONFIG) as conn, conn.cursor() as cursor:
        execute_batch(
            cursor,
            """
            INSERT INTO staging.transactions
                (tx_id, amount, currency, trade_date, counterparty, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (tx_id) DO NOTHING
            """,
            rows,
        )
    print(f"Seeded {len(rows)} transactions")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Seed mock FX transactions")
    parser.add_argument("--daily", action="store_true",
                        help="Book a small number of new transactions for today (use for daily automation)")
    parser.add_argument("--n", type=int, default=40,
                        help="Number of transactions to generate (default: 40)")
    args = parser.parse_args()

    rows = generate_transactions(n=args.n if not args.daily else 4, daily=args.daily)
    seed(rows)
