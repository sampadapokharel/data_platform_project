"""
Simple FX rates pipeline - fetch from API and load to database.
"""

import os
import requests
import psycopg2
import pandas as pd
from dotenv import load_dotenv
from psycopg2.extras import execute_batch

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

FRANKFURTER_API = "https://api.frankfurter.dev/v2/rates"


def fetch_rates(base="USD"):
    print(f"Fetching rates for {base}")
    response = requests.get(FRANKFURTER_API, params={"base": base})
    response.raise_for_status()
    data = response.json()
    # print(data)
    return data


def load_to_db(data):
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )
    cursor = conn.cursor()

    df = pd.DataFrame(data)
    rows = list(df.itertuples(index=False, name=None))  # list of tuples

    execute_batch(
        cursor,
        """
        INSERT INTO public.fx_rates (rate_date, base_currency, quote_currency, rate)
        VALUES (%s, %s, %s, %s)
        """,
        rows,
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Loaded {len(rows)} rows successfully")


if __name__ == "__main__":
    api_data = fetch_rates("USD")
    load_to_db(api_data)