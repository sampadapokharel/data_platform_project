-- ─── raw_stage.fx_rates ───────────────────────────────────────────────────
-- Populated by pipeline.py on each run.
-- One row per currency pair per trading day.
-- Land data exactly as Frankfurter returns it — no transforms here.

CREATE TABLE IF NOT EXISTS raw_stage.fx_rates (
    rate_date        DATE           NOT NULL, -- The date the rate applies to (not the ingestion date)
    base_currency    VARCHAR(3)     NOT NULL, -- The currency being converted from
    quote_currency   VARCHAR(3)     NOT NULL, -- The currency being converted to
    rate             NUMERIC(12,6)  NOT NULL, -- The exchange rate from base_currency to quote_currency
    ingested_at      TIMESTAMPTZ    NOT NULL DEFAULT NOW(), -- The timestamp when the record was ingested into the database
    CONSTRAINT fx_rates_pk PRIMARY KEY (rate_date, base_currency, quote_currency)
);

-- ─── raw_stage.transactions ───────────────────────────────────────────────
-- Seeded manually once at project start.
-- Represents your mock open book of business.
-- USD value of these records changes as fx_rates grows — the table itself does not.

CREATE TABLE IF NOT EXISTS raw_stage.transactions (
    tx_id        VARCHAR(20)    NOT NULL, -- Unique transaction identifier
    amount       NUMERIC(15,2)  NOT NULL, -- The amount of the transaction in the specified currency
    currency     VARCHAR(3)     NOT NULL, -- The currency of the transaction amount (e.g., USD, EUR, GBP)
    trade_date   DATE           NOT NULL, -- The date the transaction was executed
    counterparty VARCHAR(100)   NOT NULL, -- The name of the counterparty involved in the transaction
    status       VARCHAR(20)    NOT NULL DEFAULT 'OPEN', -- The status of the transaction (e.g., OPEN, SETTLED, QUARANTINE)
    CONSTRAINT transactions_pk PRIMARY KEY (tx_id),
    CONSTRAINT status_check CHECK (status IN ('OPEN', 'SETTLED', 'QUARANTINE'))
);

-- Seed transactions
INSERT INTO raw_stage.transactions 
    (tx_id, amount, currency, trade_date, counterparty, status)
VALUES
    ('TXN-001', 10000.00,  'EUR', '2026-05-01', 'Client Alpha',   'OPEN'),
    ('TXN-002', 5000.00,   'GBP', '2026-05-10', 'Client Beta',    'OPEN'),
    ('TXN-003', 500000.00, 'JPY', '2026-05-15', 'Client Gamma',   'OPEN'),
    ('TXN-004', 25000.00,  'EUR', '2026-05-18', 'Client Delta',   'OPEN'),
    ('TXN-005', 8750.00,   'GBP', '2026-05-20', 'Client Epsilon', 'SETTLED');