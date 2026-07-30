# Initial Architectural Assessment

## Overview

This document provides an initial architectural audit of the data platform using the five core pillar framework documents in the docs directory. The assessment compares the documented architectural principles with the current implementation in the repository.

## 1. Pillar 1: Ingestion & Processing

### Assessment
The implementation in scripts/pipeline.py is a scheduled batch ingestion pipeline that fetches FX rates from the Frankfurter API and loads them into the staging schema. This is a good fit for the documented requirement of acceptable delay rather than real-time analytics.

### ETL vs. ELT
- The current pattern is closer to a lightweight ELT-style design because data is loaded directly into a staging table and downstream logic is expressed in SQL views.
- It is not a full ELT implementation in the enterprise sense, because there is no substantial warehouse-side transformation layer, no in-flight data quality enforcement, and no separate raw/curated stages.
- From a framework perspective, this is acceptable for a PoC, but it is still a very thin pipeline.

### Latency Pattern
- The latency pattern is batch/scheduled, not real-time.
- That aligns well with the business use case: FX rates are not typically needed in sub-second streaming form for a daily risk-exposure dashboard.

### Anti-Pattern Review
- It does not violate the “Streaming for Reporting” anti-pattern, since it is not trying to use streaming for a reporting workload.
- The main gap is operational robustness: there is no obvious retry/backoff logic, dead-letter handling, or monitoring around failed API calls or partial loads.

### Verdict
- Status: Mostly Aligned
- Grade: B

## 2. Pillar 2: Storage & Persistence

### Assessment
The storage design in schema/01_staged_tables.sql uses PostgreSQL on Supabase, which is a sensible choice for this PoC.

### Appropriateness of PostgreSQL on Supabase
- For a small, relational, finance-style demo, PostgreSQL is appropriate and pragmatic.
- It is especially well suited to this workload because the platform is centered on structured transactions and FX rates rather than very large semi-structured data.
- For a true enterprise-scale analytics platform, however, a dedicated warehouse or a more specialized OLAP engine would eventually be preferable.

### Analytics on Staging Tables
- The current analytics layer in schema/02_analytics.sql queries the staging tables directly through SQL views.
- This is acceptable for a prototype and keeps the architecture simple.
- However, it does introduce a risk of the “Analytics Bottleneck” described in the framework: as query volume, history size, or dashboard concurrency rises, running analytical logic against the same database used for ingestion and operational state can degrade performance.

### Verdict
- Status: Minor Trade-off
- Grade: B-

## 3. Pillar 3: Management & Governance

### Assessment
The governance story is partially present but not yet fully mature.

### Data Quality Handling
- The implementation does not currently use a formal framework such as Great Expectations, dbt tests, or similar automated validation checks.
- That means data-quality expectations are mostly implicit rather than enforced in the pipeline.

### Missing FX Rates
- Missing FX rates are handled reasonably well in schema/02_analytics.sql:
  - the logic uses a left join to the rate table,
  - rows with no rate become null,
  - and they are surfaced in the missing-rate view.
- This is a good operational pattern because it prevents bad totals from silently corrupting metrics.

### Quarantined Records
- Quarantined records are represented through the QUARANTINE status in schema/01_staged_tables.sql.
- The analytics views explicitly exclude them from exposure calculations, which is aligned with the protective design intent.
- This is a strong basic governance pattern for a PoC.

### Alignment with Step 4 of the Core Logic Matrix
- The framework calls for automated quality testing and anomaly detection when data quality risk is high-impact.
- The current platform does not yet meet that threshold, because the quality controls are mostly manual and view-based rather than pipeline-embedded.
- So the implementation is directionally aligned, but not fully compliant with the governance framework.

### Verdict
- Status: Needs Improvement
- Grade: C+

## 4. Pillar 4: Access & Acceleration

### Assessment
The analytics layer in schema/02_analytics.sql uses standard SQL views. For a small PoC, that is entirely reasonable.

### Are Standard Views Sufficient?
- For current usage, yes.
- The views are simple enough that they can support a small dashboard and low-to-moderate concurrency without major issues.

### When Materialized Views Become Necessary
- If Grafana or other consumers repeatedly query the same aggregates, especially over growing history, then standard views will begin to re-compute the same logic repeatedly.
- In that scenario, materialized views would be a strong next step, especially for:
  - open_exposure_usd_view
  - exposure_trend_view
  - rate_volatility_view

### Verdict
- Status: Minor Trade-off
- Grade: B-

## 5. Pillar 5: Consumption & Analytics

### Assessment
The current consumption layer is fairly strong for a PoC because the main metric logic is centralized in the analytics views rather than embedded in individual dashboards.

### Centralization of Metrics
- The SQL in schema/02_analytics.sql centralizes the business logic for exposure, trend, volatility, missing-rate tracking, and quarantine handling.
- That is a good design choice and directly helps prevent the “Dashboard Graveyard” anti-pattern described in docs/5-Consumption&Analytics.md.

### Grafana Readiness
- The metrics are exposed through well-named views in README.md, which makes them natural inputs for Grafana.
- The architecture is therefore aligned with the framework’s goal of shared definitions rather than scattered dashboard logic.

### Remaining Gap
- It is still a lightweight semantic layer, not a full enterprise semantic layer.
- For future scaling, a tool such as dbt metrics, LookML, or a similar semantic layer would provide greater consistency and governance.

### Verdict
- Status: Mostly Aligned
- Grade: B

## Overall Executive Summary

This platform is a strong proof-of-concept architecture. It demonstrates a clear end-to-end story: ingest FX rates, store them relationally, model exposure metrics in views, and expose them for dashboard consumption. The design is simple, understandable, and practical for a small team or demo environment.

The main weakness is not the basic architecture itself; it is that the platform has not yet fully matured into an enterprise-grade governed analytics platform. The biggest gaps are:
- more formal data-quality testing,
- stronger separation between operational and analytical workloads,
- and a more explicit semantic/governance layer.

### Overall Assessment
- Overall Status: Good PoC, Needs Maturation
- Overall Grade: B-

## Audit Matrix

| Pillar | Status | Grade | Summary |
|---|---|---:|---|
| Ingestion & Processing | Mostly Aligned | B | Batch-oriented and suitable for FX rates; no major anti-pattern violation. |
| Storage & Persistence | Minor Trade-off | B- | PostgreSQL/Supabase is appropriate for PoC, but analytics on the same database can become a bottleneck. |
| Management & Governance | Needs Improvement | C+ | Missing-rate and quarantine handling are good, but automated quality tests and lineage controls are missing. |
| Access & Acceleration | Minor Trade-off | B- | Standard views are fine now; materialized views will help as usage grows. |
| Consumption & Analytics | Mostly Aligned | B | Metric logic is centralized well and helps avoid dashboard fragmentation. |

## Top Recommendations for Future Scaling

1. Introduce a true ELT + data-quality pipeline
   - Add a curated/analytics layer with dbt or equivalent SQL transformations.
   - Enforce automated tests for missing values, unexpected nulls, and rate anomalies.

2. Separate analytics from the operational database
   - Move heavy reporting to a dedicated warehouse or read replica.
   - Add materialized views where dashboards repeatedly query the same aggregates.

3. Formalize governance and semantic modeling
   - Add lineage tracking, a data catalog, and a shared semantic layer for business metrics.
   - Introduce role-based access and masking for any future PII or regulated data.
