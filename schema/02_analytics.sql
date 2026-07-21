-- These views replace the need to run manual queries — querying a view always
-- reflects the current state of the underlying tables. Every time a view is queried
-- (e.g. by Grafana), it runs against the latest data in staging automatically.

-- ─── analytics_dw.transactions_usd_equivalent_view ───────────────────────────
-- USD value of every transaction using the latest available FX rate.
-- Uses DISTINCT ON to guarantee one rate per currency (most recent rate_date).
-- When no rate is available, usd_equivalent is NULL — these rows appear in
-- missing_fx_rates_view for investigation rather than corrupting totals.

CREATE OR REPLACE VIEW analytics_dw.transactions_usd_equivalent_view AS
WITH latest_rates AS (
    SELECT DISTINCT ON (quote_currency)
        quote_currency,
        rate,
        rate_date
    FROM staging.fx_rates
    WHERE base_currency = 'USD'
      AND rate_date <= CURRENT_DATE
    ORDER BY quote_currency, rate_date DESC
)
SELECT
    t.tx_id,
    t.counterparty,
    t.trade_date,
    t.currency,
    t.amount AS original_amount,
    t.status,
    CASE
        WHEN t.currency = 'USD' THEN t.amount
        ELSE ROUND((t.amount / r.rate)::numeric, 2)
    END AS usd_equivalent,
    r.rate AS fx_rate_used,
    r.rate_date,
    CASE
        WHEN r.rate IS NULL THEN 'No FX rate available'
        WHEN r.rate_date < CURRENT_DATE THEN 'Historical rate'
        ELSE 'Current rate'
    END AS rate_status
FROM staging.transactions t
LEFT JOIN latest_rates r ON r.quote_currency = t.currency
ORDER BY t.trade_date DESC;


-- ─── analytics_dw.open_exposure_usd_view ─────────────────────────────────────
-- Total USD exposure across OPEN transactions where an FX rate is available.
-- SETTLED and QUARANTINE transactions are excluded by design.
-- Transactions missing a rate are also excluded — see missing_fx_rates_view.

CREATE OR REPLACE VIEW analytics_dw.open_exposure_usd_view AS
SELECT
    COUNT(DISTINCT tx_id)                   AS open_transaction_count,
    COUNT(DISTINCT counterparty)            AS unique_counterparties,
    COUNT(DISTINCT currency)                AS unique_currencies,
    SUM(original_amount)                    AS total_open_original_amount,
    SUM(usd_equivalent)                     AS total_open_exposure_usd,
    MIN(usd_equivalent)                     AS min_transaction_usd,
    MAX(usd_equivalent)                     AS max_transaction_usd,
    ROUND(AVG(usd_equivalent)::numeric, 2)  AS avg_transaction_usd
FROM analytics_dw.transactions_usd_equivalent_view
WHERE status = 'OPEN'
  AND usd_equivalent IS NOT NULL;


-- ─── analytics_dw.exposure_trend_view ────────────────────────────────────────
-- Total USD exposure per trading day over the last 30 days.
-- Uses each day's actual FX rate rather than today's rate, so the trend
-- reflects real rate movement over time.
-- Note: transaction statuses reflect current state — this shows what today's
-- open book would have been worth on each past date, not historical positions.

CREATE OR REPLACE VIEW analytics_dw.exposure_trend_view AS
SELECT
    r.rate_date,
    COUNT(DISTINCT t.tx_id)     AS open_transaction_count,
    SUM(t.amount / r.rate)      AS total_usd_exposure
FROM staging.transactions t
JOIN staging.fx_rates r
    ON  r.quote_currency = t.currency
    AND r.base_currency  = 'USD'
    AND r.rate_date >= CURRENT_DATE - INTERVAL '30 days'
WHERE t.status = 'OPEN'
GROUP BY r.rate_date
ORDER BY r.rate_date;


-- ─── analytics_dw.rate_volatility_view ───────────────────────────────────────
-- FX rate volatility per currency pair over the loaded history.
-- Useful for identifying which exposures carry the most rate risk.
-- Excludes pairs with only one day of data (stddev would be meaningless).

CREATE OR REPLACE VIEW analytics_dw.rate_volatility_view AS
SELECT
    base_currency,
    quote_currency,
    COUNT(DISTINCT rate_date)                                       AS trading_days,
    MIN(rate)                                                       AS min_rate,
    MAX(rate)                                                       AS max_rate,
    ROUND(AVG(rate)::numeric, 3)                                    AS avg_rate,
    ROUND(STDDEV(rate)::numeric, 3)                                 AS rate_stddev,
    ROUND(((MAX(rate) - MIN(rate)) / AVG(rate) * 100)::numeric, 2) AS range_pct,
    MAX(rate_date)                                                  AS most_recent_date,
    MIN(rate_date)                                                  AS earliest_date
FROM staging.fx_rates
GROUP BY base_currency, quote_currency
HAVING COUNT(DISTINCT rate_date) > 1
ORDER BY rate_stddev DESC;


-- ─── analytics_dw.missing_fx_rates_view ──────────────────────────────────────
-- OPEN transactions excluded from exposure calculations due to a missing FX rate.
-- Investigate here when a currency is not covered by the Frankfurter API or
-- rates have not yet been loaded for that currency.

CREATE OR REPLACE VIEW analytics_dw.missing_fx_rates_view AS
SELECT
    tx_id,
    counterparty,
    trade_date,
    currency,
    original_amount,
    rate_status
FROM analytics_dw.transactions_usd_equivalent_view
WHERE status = 'OPEN'
  AND usd_equivalent IS NULL;


-- ─── analytics_dw.quarantined_transactions_view ───────────────────────────────
-- Transactions marked QUARANTINE on the source record.
-- These have a known data quality issue and are excluded from all exposure
-- calculations until investigated and either corrected or written off.

CREATE OR REPLACE VIEW analytics_dw.quarantined_transactions_view AS
SELECT
    tx_id,
    counterparty,
    trade_date,
    currency,
    original_amount,
    usd_equivalent,
    fx_rate_used,
    rate_date,
    rate_status
FROM analytics_dw.transactions_usd_equivalent_view
WHERE status = 'QUARANTINE';
