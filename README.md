# FX Settlement Risk Monitor
### Data Platform Engineering Blueprint — Galatea Associates

A hands-on data engineering project built for the Data Platforms Domain Circle. This system ingests live foreign exchange rates, joins them against a book of open trade allocations, and surfaces daily USD exposure metrics for a simulated risk desk.

---

## What It Does

Galatea acts as a financial intermediary for institutional clients executing foreign currency transactions. At any given moment the firm holds a book of open positions denominated in various currencies. This system answers one question daily:

> *Given a set of open trade allocations denominated in different currencies, what is our total USD-equivalent exposure today, and how has that changed over the past 30 days?*

---

## Tech Stack

| Layer | Tool |
|---|---|
| Source API | [Frankfurter v2](https://frankfurter.dev) — free, no auth required |
| Pipeline | Python (`requests`, `psycopg2`) |
| Database | PostgreSQL via [Supabase](https://supabase.com) free tier |
| SQL Client | pgAdmin 4 / DBeaver / TablePlus |
| Reporting | Metabase (Week 6) |
| Version Control | GitHub |

---

## Project Structure

```
/
├── api/                    # FastAPI downstream application (Week 6)
├── schema/
│   ├── 00_schemas.sql      # Creates staging and analytics_dw schemas
│   ├── 01_staged_tables.sql   # DDL for fx_rates and transactions tables
│   └── 02_analytics.sql    # Views, masking, and quarantine logic 
├── scripts/
│   ├── pipeline.py         # Main orchestration script
│   └── chaos_monkey.sql    # Chaos injection scripts (Week 3+)
├── .env                    # Local credentials — never committed
├── .gitignore
└── README.md
```

---

## Data Model

**`staging.fx_rates`** — Populated by the pipeline on every run. One row per currency pair per trading day. Sourced from the Frankfurter API with USD as the base currency.

**`staging.transactions`** — Seeded manually. Each row is a trade allocation — an open position Galatea holds on behalf of a client. Status is OPEN, SETTLED, or QUARANTINE.

**`analytics_dw.vw_usd_exposure`** — A SQL view joining the two tables above. Divides each open transaction amount by the corresponding USD rate to produce its dollar equivalent. The sum is the total exposure number.

---

## Setup

**Prerequisites**
- Python 3.x with `requests` and `psycopg2-binary` installed
- pgAdmin 4 or another PostgreSQL client
- Access to the shared Supabase instance (get the session pooler connection string from a team member — do not share via Slack or shared documents)

**Database setup**

Connect to the shared Supabase instance using the session pooler connection string (port 5432). Then run the schema files in order:

```sql
-- 1. Create schemas
\i schema/00_schemas.sql

-- 2. Create tables and seed transactions
\i schema/01_staged_tables.sql
```

Verify setup:
```sql
SELECT * FROM staging.transactions;
SELECT * FROM staging.fx_rates;
```

`transactions` should return 5 rows. `fx_rates` should return 0 rows until the pipeline runs.

**Environment variables**

Create a `.env` file in the project root (this file is gitignored — never commit it):

```
DB_HOST=your-session-pooler-host
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres.yourprojectref
DB_PASSWORD=your-password
```

**Running the pipeline**

On first setup, seed 30 days of historical FX rates:
```bash
python scripts/pipeline.py --backfill
```

For daily runs (fetches today's rates only):
```bash
python scripts/pipeline.py
```

---

## Connection Note

Supabase free tier direct connections (`db.xxx.supabase.co`) may fail to resolve on some networks due to IPv6 routing. Use the **session pooler** connection string from Project Settings → Database in the Supabase dashboard instead.

---

## Constraints

- **Time commitment:** 1–2 hours per person per week
- **Cost:** 100% free tier tooling
- **Supabase free tier** pauses after 7 days of inactivity — run a query or set up a cron ping to keep it alive

---

## Roadmap

| Week | Focus |
|---|---|
| 1 | Foundations — shared database, schemas, raw table DDL |
| 2 | Pipeline — Frankfurter ingestion, first data load |
| 3 | Governance — USD exposure view, data masking, chaos injection |
| 4 | Quarantine — bad record routing, data quality views |
| 5 | Performance — materialized views, EXPLAIN analysis |
| 6 | Demo — Metabase dashboard, live fire chaos drill |