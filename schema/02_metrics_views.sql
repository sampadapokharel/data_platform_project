-- 1. USD-equivalent value of each transaction using latest available FX rate

CREATE OR REPLACE VIEW staging.transactions_usd_equivalent_view AS
WITH latest_rates AS (
    SELECT DISTINCT quote_currency,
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
    t.amount as original_amount,
    t.status,
    CASE
        WHEN t.currency = 'USD' THEN t.amount
        ELSE ROUND((t.amount / COALESCE(r.rate, 1))::numeric, 2)
    END as usd_equivalent,
    COALESCE(r.rate, 1) as fx_rate_used,
    COALESCE(r.rate_date, t.trade_date) as rate_date,
    CASE
        WHEN r.rate IS NULL THEN 'No FX rate available'
        WHEN r.rate_date < CURRENT_DATE THEN 'Historical rate'
        ELSE 'Current rate'
    END as rate_status
FROM staging.transactions t
LEFT JOIN latest_rates r ON r.quote_currency = t.currency
ORDER BY t.trade_date DESC;

-- 2. Total open exposure in USD (across all open transactions)
CREATE OR REPLACE VIEW staging.open_exposure_usd_view AS
SELECT
    COUNT(DISTINCT tx_id) as open_transaction_count,
    COUNT(DISTINCT counterparty) as unique_counterparties,
    COUNT(DISTINCT currency) as unique_currencies,
    SUM(original_amount) as total_open_original_amount,
    SUM(usd_equivalent) as total_open_exposure_usd,
    MIN(usd_equivalent) as min_transaction_usd,
    MAX(usd_equivalent) as max_transaction_usd,
    ROUND(AVG(usd_equivalent)::numeric, 2) as avg_transaction_usd
FROM staging.transactions_usd_equivalent_view
WHERE status = 'OPEN';

-- 3. Exchange rate volatility by currency 
CREATE OR REPLACE VIEW staging.rate_volatility_view AS
SELECT
    base_currency,
    quote_currency,
    COUNT(DISTINCT rate_date) as trading_days,
    MIN(rate) as min_rate,
    MAX(rate) as max_rate,
    ROUND(AVG(rate)::numeric, 3) as avg_rate,
    ROUND(STDDEV(rate)::numeric, 3) as rate_stddev,
    ROUND(((MAX(rate) - MIN(rate)) / AVG(rate) * 100)::numeric, 2) as range_per,
    MAX(rate_date) as most_recent_date,
    MIN(rate_date) as earliest_date
FROM staging.fx_rates
GROUP BY base_currency, quote_currency
HAVING COUNT(DISTINCT rate_date) > 1
ORDER BY rate_stddev DESC;
