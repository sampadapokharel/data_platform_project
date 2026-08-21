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
| Visualization | Grafana Cloud (free tier) |
| Automation | GitHub Actions |
| Version Control | GitHub |

---

## Project Structure

```
/
├── .github/
│   └── workflows/
│       ├── daily_pipeline.yml            # Loads today's FX rates (8am UTC, weekdays)
│       └── daily_seed_transactions.yml   # Books mock transactions (8:30am UTC, weekdays)
├── api/                                  # FastAPI downstream application (future)
├── schema/
│   ├── 00_schemas.sql                    # Creates staging and analytics_dw schemas
│   ├── 01_staged_tables.sql              # DDL for fx_rates and transactions tables
│   └── 02_analytics.sql                  # Analytics views in analytics_dw
├── scripts/
│   ├── pipeline.py                       # Fetches FX rates from Frankfurter and loads to DB
│   └── seed_transactions.py              # Generates mock institutional transactions
├── .env                                  # Local credentials — never committed
├── .env.example                          # Template for required environment variables
├── .gitignore
└── README.md
```

---

## Data Model

**`staging.fx_rates`** — Populated by `pipeline.py` on every run. One row per currency pair per trading day. Sourced from the Frankfurter API with USD as the base currency.

**`staging.transactions`** — Populated by `seed_transactions.py`. Each row is a trade allocation. Status is OPEN (active exposure), SETTLED (closed), or QUARANTINE (data quality issue).

**`analytics_dw` views:**
| View | Description |
|---|---|
| `transactions_usd_equivalent_view` | USD value of every transaction using the latest available FX rate |
| `open_exposure_usd_view` | Total USD exposure across all OPEN transactions |
| `exposure_trend_view` | Total USD exposure per trading day over the last 30 days |
| `rate_volatility_view` | FX rate volatility per currency pair over loaded history |
| `missing_fx_rates_view` | OPEN transactions excluded due to a missing FX rate |
| `quarantined_transactions_view` | Transactions flagged with data quality issues |

---

## Transaction Lifecycle

```
OPEN → SETTLED    (normal — position closed)
OPEN → QUARANTINE (data quality issue — excluded from exposure until resolved)
```

Transactions always start as OPEN. QUARANTINE is a state a transaction moves into, not a starting status.

---

## Setup

**Prerequisites**
- Python 3.x
- pgAdmin 4, DBeaver, or TablePlus (or Supabase SQL Editor)
- Access to the shared Supabase instance (get the session pooler connection string from a team member — do not share via Slack or shared documents)

**1. Create a virtual environment and install dependencies**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Environment variables**

Copy `.env.example` to `.env` and fill in the Supabase session pooler credentials:

```bash
cp .env.example .env
```

**3. Database setup**

Connect to the shared Supabase instance and run the schema files in order via the SQL Editor:

```sql
\i schema/00_schemas.sql       -- creates staging and analytics_dw schemas
\i schema/01_staged_tables.sql -- creates fx_rates and transactions tables
\i schema/02_analytics.sql     -- creates analytics views
```

**4. Seed historical data**

Backfill FX rates from a start date (use the project's earliest transaction date or earlier):
```bash
python scripts/pipeline.py --date-from 2026-05-01
```

Seed an initial batch of mock transactions:
```bash
python scripts/seed_transactions.py
```

**5. Verify**

```sql
SELECT COUNT(*) FROM staging.fx_rates;
SELECT COUNT(*) FROM staging.transactions;
SELECT * FROM analytics_dw.open_exposure_usd_view;
SELECT * FROM analytics_dw.exposure_trend_view;
```

---

## Running Scripts Manually

**Pipeline — FX rate ingestion:**
```bash
python scripts/pipeline.py                              # today's rates only
python scripts/pipeline.py --backfill                   # last 30 days
python scripts/pipeline.py --date-from 2026-05-01       # custom start date through today
python scripts/pipeline.py --date-from 2026-05-01 --date-to 2026-06-01  # custom range
```

**Transaction seeding:**
```bash
python scripts/seed_transactions.py                     # bulk seed (40 transactions, random dates)
python scripts/seed_transactions.py --daily             # book 4 new transactions for today
python scripts/seed_transactions.py --n 100             # bulk seed with custom count
```


**Bad-data injection (testing & dry-run):**

- `scripts/seed_transactions.py` now includes an `apply_bad_data` mutation helper and CLI flags to inject configurable bad records for testing data-quality handling. Use `--bad-rate` (0–1), `--bad-severity` (low|medium|high), `--bad-seed` for reproducibility, and `--dry-run` to avoid writing to the DB.

Example (prints mutated rows and a mutation log; does not write to DB):

```bash
python scripts/seed_transactions.py --n 50 --bad-rate 0.05 --bad-seed 42 --bad-severity medium --dry-run
```


---

## Automation

Both scripts run automatically via GitHub Actions on weekdays:

| Workflow | Schedule | What it does |
|---|---|---|
| `daily_pipeline.yml` | 8:00am UTC Mon–Fri | Loads today's FX rates |
| `daily_seed_transactions.yml` | 8:30am UTC Mon–Fri | Books 4 new mock transactions |

Trigger either manually from the **Actions** tab on GitHub using **Run workflow**.

Secrets required in repository settings: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.

---

## Connection Note

Supabase free tier direct connections (`db.xxx.supabase.co`) may fail to resolve on some networks due to IPv6 routing. Use the **session pooler** connection string from Project Settings → Database in the Supabase dashboard instead.

---

## Constraints

- **Time commitment:** 1–2 hours per person per week
- **Cost:** 100% free tier tooling
- **Supabase free tier** pauses after 7 days of inactivity — the daily GitHub Actions keep it alive automatically

---

## Roadmap

| Week | Focus |
|---|---|
| 1 | Foundations — shared database, schemas, raw table DDL |
| 2 | Pipeline — Frankfurter ingestion, analytics views, GitHub Actions automation |
| 3 | Governance — data masking, chaos injection |
| 4 | Quarantine — bad record routing, data quality workflows |
| 5 | Performance — materialized views, EXPLAIN analysis |
| 6 | Demo — Grafana dashboard, live fire chaos drill |
