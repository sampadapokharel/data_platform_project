"""
FX rates pipeline - fetch from Frankfurter API and load to Supabase.
"""

import os
import requests
import psycopg2
import argparse
from datetime import date, timedelta
from dotenv import load_dotenv
from psycopg2.extras import execute_batch

load_dotenv()

FRANKFURTER_API = "https://api.frankfurter.dev/v2/rates"

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

def fetch_rates(base="USD", date_from=None, date_to=None) -> list[tuple]:
    params = {"base": base}
    if date_from:
        params["from"] = date_from
    if date_to:
        params["to"] = date_to
    response = requests.get(FRANKFURTER_API, params=params)
    response.raise_for_status()
    data = response.json()
    return [
        (row["date"], row["base"], row["quote"], row["rate"])
        for row in data
    ]

def load_to_db(rows: list[tuple]) -> None:
    with psycopg2.connect(**DB_CONFIG) as conn, conn.cursor() as cursor:
        execute_batch(
            cursor,
            """
            INSERT INTO staging.fx_rates (rate_date, base_currency, quote_currency, rate)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (rate_date, base_currency, quote_currency) DO NOTHING
            """,
            rows,
        )
    print(f"Loaded {len(rows)} rows")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FX rates pipeline")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--backfill", action="store_true",
                       help="Fetch the last 30 days of rates")
    group.add_argument("--date-from", type=str, metavar="YYYY-MM-DD",
                       help="Fetch rates starting from this date")
    parser.add_argument("--date-to", type=str, metavar="YYYY-MM-DD",
                        help="End date for --date-from (default: today)")
    args = parser.parse_args()

    if args.backfill:
        date_from = (date.today() - timedelta(days=30)).isoformat()
        date_to = date.today().isoformat()
        rows = fetch_rates("USD", date_from=date_from, date_to=date_to)
    elif args.date_from:
        date_to = args.date_to or date.today().isoformat()
        rows = fetch_rates("USD", date_from=args.date_from, date_to=date_to)
    else:
        rows = fetch_rates("USD")

    load_to_db(rows)