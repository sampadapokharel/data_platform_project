import os
import random
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host":     os.getenv("DB_HOST"),
    "port":     os.getenv("DB_PORT", "5432"),
    "dbname":   os.getenv("DB_NAME"),
    "user":     os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}

def get_settlement_candidates() -> list[str]:

    with psycopg2.connect(**DB_CONFIG) as conn, conn.cursor() as cursor:
        cursor.execute("""
            SELECT tx_id
            FROM staging.transactions
            WHERE status = 'OPEN'
            AND trade_date <= CURRENT_DATE - INTERVAL '14 days'
        """)
        rows = cursor.fetchall()
    return [row[0] for row in rows]

def settle_transactions(tx_ids) -> None:

    if not tx_ids:
        print("No transactions to settle.")
        return
    
    k = max(1, int(len(tx_ids) * 0.25))  # Settle 25% of eligible transactions
    to_settle = random.sample(tx_ids, k)

    with psycopg2.connect(**DB_CONFIG) as conn, conn.cursor() as cursor:
        cursor.execute("""
            UPDATE staging.transactions
            SET status = 'SETTLED'
            WHERE tx_id = ANY(%s)
        """, (to_settle,))
    print(f"Settled {len(to_settle)} transactions.")

if __name__ == "__main__":
    candidates = get_settlement_candidates()
    print(f"Found {len(candidates)} transactions eligible for settlement.")
    settle_transactions(candidates)