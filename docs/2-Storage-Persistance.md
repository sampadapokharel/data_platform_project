\# AI Skill Blueprint: Pillar 2 (Part A) – Core Engine Framework  
**Classification:** Galatea Internal Advisory Framework  
**Track:** Architect Knowledge Base  
**Status:** Version 1.4 (Document 1 of 2\)

---

## 1\. System Objective

Evaluate a client's dataset characteristics, access patterns, scalability requirements, and financial constraints to autonomously diagnose, validate, and recommend the optimal data storage architecture. This skill ensures Galatea provides objective architectural validation, steering clients away from expensive technical debt or misaligned infrastructure.

---

## 2\. The Discovery Protocol (AI Context Variables)

To execute this skill, the AI Agent must extract or solicit the following standardized telemetry variables from client documentation, system logs, or stakeholder interviews:

| Variable Name | Permitted Values | Description |
| :---- | :---- | :---- |
| `[Data_Structure]` | `[Structured]` / `[Semi-Structured]` / `[Unstructured]` | Tabular tables vs. JSON/XML documents vs. raw text/logs/binary files. |
| `[Transaction_Type]` | \`OLAP\` (Analytical) / \`OLTP\` (Transactional) | Deep analytical joins across millions of rows vs. high-velocity individual row reads/writes. |
| `[Consistency_Model]` | \`Strict_ACID\` / \`Eventual_Consistency\` | Absolute transactional integrity (e.g., ledgers) vs. acceptable downstream propagation delay. |
| `[Access_Pattern]` | \`Point_Lookups\` / \`Range_Scans\` / \`Ad_Hoc_Exploration\` | Single-key fetching vs. historical trend querying vs. unpredictable citizen-data scientist queries. |
| `[Growth_Pattern]` | \`Predictable_Linear\` / \`Bursty_Unpredictable\` | Steady resource requirements vs. massive, sudden spikes in usage or volume. |
| `[Regulatory_Scope]` | \`High_Risk\` / \`Standard\` | Subject to intense auditing (e.g., FINRA, GDPR, HIPAA) requiring point-in-time recovery and strict isolation. |

---

## 3\. Core Logic Matrix (The Decision Routing Engine)

```
START: Evaluate [Data_Structure]
IF [Data_Structure] == "Unstructured" THEN:
    RECOMMEND: Data Lake Architecture (Object Storage: AWS S3 / Azure Blob Storage).
    GOTO HANDOFF_TO_DOCUMENT_2.
ELSE IF [Data_Structure] == "Structured" OR "Semi-Structured" THEN:
    GOTO WORKLOAD_EVALUATION.
WORKLOAD_EVALUATION:
    IF [Transaction_Type] == "OLTP" THEN
        GOTO OLTP_ROUTING.
    ELSE IF [Transaction_Type] == "OLAP" THEN
        GOTO OLAP_ROUTING.
OLTP_ROUTING:
    IF [Consistency_Model] == "Strict_ACID" THEN:
        IF [Growth_Pattern] == "Bursty_Unpredictable" THEN:
            RECOMMEND: Distributed Cloud SQL (e.g., CockroachDB, AWS Aurora Serverless).
        ELSE:
            RECOMMEND: Traditional Relational DB (e.g., PostgreSQL, Oracle DB).
    ELSE IF [Consistency_Model] == "Eventual_Consistency" THEN:
        IF [Access_Pattern] == "Point_Lookups" THEN:
            RECOMMEND: NoSQL In-Memory/Key-Value Store (e.g., Redis for caching layer, DynamoDB for persistent state).
        ELSE IF [Access_Pattern] == "Range_Scans" THEN:
            RECOMMEND: NoSQL Document Store (e.g., MongoDB).
    GOTO HANDOFF_TO_DOCUMENT_2.
OLAP_ROUTING:
    IF [Access_Pattern] == "Ad_Hoc_Exploration" AND [Growth_Pattern] == "Bursty_Unpredictable" THEN:
        RECOMMEND: Separated Compute/Storage Cloud Data Warehouse (e.g., Snowflake).
    ELSE IF [Access_Pattern] == "Range_Scans" AND [Data_Structure] == "Semi-Structured" THEN:
        RECOMMEND: Unified Lakehouse Platform (e.g., Databricks Delta Lake).
    GOTO HANDOFF_TO_DOCUMENT_2.
HANDOFF_TO_DOCUMENT_2:
    CALL: Document_2_Evaluators(Primary_Recommendation, [Access_Pattern], [Regulatory_Scope]).
    EXIT.

```

---

## Pillar-Specific Decision Points

The shared template handles the generic scoring and penalty logic; this pillar adds storage-specific routing heuristics that materially change the recommendation:

* For `OLTP` workloads with `Strict_ACID` consistency and `Bursty_Unpredictable` growth, favor distributed cloud SQL; otherwise choose a traditional relational database.
* For `OLTP` workloads with `Eventual_Consistency`, use an in-memory or key-value store for point lookups and a document store for range scans.
* For `OLAP` workloads with `Ad_Hoc_Exploration` and bursty growth, prefer a separated compute/storage warehouse; for semi-structured range scans, prefer a lakehouse architecture.
* For high-risk regulatory scope, require immutable audit trails, CMK/HSM encryption, and localized residency controls.

## 4\. Operational Constraints & Access Optimization (Variable 4 Evaluator)

*This section runs immediately after Document 1's primary selection to append necessary performance-tier sub-infrastructure.*

* **IF `[Access_Pattern]` \== Point_Lookups AND `[Transaction_Type]` \== OLTP:**  
  * Enforce secondary B-Tree indexing on all foreign lookup keys.  
  * If throughput demands exceed 10,000 reads/sec, automatically append an in-memory caching tier (e.g., Redis) directly in front of the relational store to prevent disk I/O bottlenecks.

* **IF `[Access_Pattern]` \== Range_Scans AND `[Transaction_Type]` \== OLAP:**  
  * Enforce an optimized columnar compression storage format (e.g., Parquet, ORC, or Delta tables) to minimize the physical bytes scanned during multi-row historical fetches.

* **IF `[Access_Pattern]` \== Ad_Hoc_Exploration:**  
  * Require the target engine to support metadata-driven micro-partitioning (e.g., Snowflake's automatic clustering keys) so unoptimized user queries do not trigger massive full table scans and explode compute billing.

---

## 5\. Regulatory & Compliance Gate (Variable 5 Evaluator)

*This section forces the AI to evaluate security compliance parameters before finalized release of the architecture design.*

### CASE 1: `[Regulatory_Scope]` \== High_Risk

If the client operates in Banking, Capital Markets, Healthcare, or highly scrutinized FINRA/GDPR environments, the AI must append and enforce the following engineering mandates onto the primary recommendation:

1. **Immutable Audit Trails:** Storage must utilize append-only logging layers or native Cloud Time-Travel mechanisms to allow point-in-time state recovery for regulatory auditing.  
2. **Cryptographic Protection:** Mandate encryption at rest using Customer-Managed Keys (CMK) via cloud Hardware Security Modules (HSM), rather than provider-managed default keys.  
3. **Data Anonymization:** Inject an automatic orchestration hook to interface with Pillar 3 (Governance) to apply dynamic data masking or column-level tokenization on fields flagged as PII during storage runtime operations.  
4. **Residency Guardrails:** If geographical constraints exist, explicitly mandate localized database regions (e.g., AWS EU-West-1 for GDPR data sovereignty compliance).

### CASE 2: `[Regulatory_Scope]` \== Standard

If the client operates in standard internal business analytics or non-regulated SaaS environments:

1. Rely on default cloud provider-managed encryption keys (SSE-S3/SSE-KMS).  
2. Apply standard daily automated snapshot policies with a baseline 30-day retention window.

---

## 6\. Architectural Guardrails & Anti-Patterns

*Hard-coded runtime boundaries within the AI's generation engine to instantly fail unsafe architectural proposals.*

1. **Anti-Pattern: The Analytics Bottleneck** *Rule:* Never route analytical (\`OLAP\`) workloads directly to an operational relational database (e.g., running intensive multi-year reports on a live Oracle production transaction instance). This induces database thread starvation and risks high-severity application outages.  
2. **Anti-Pattern: The Latency Mismatch** *Rule:* Never route ultra-low latency sub-millisecond point lookups to a Cloud Data Warehouse (e.g., attempting to fetch a single customer profile in real-time using Snowflake). The metadata compilation overhead will introduce unacceptable delays; route to \`Point_Lookups\` optimized architectures (Redis/DynamoDB) instead.  
3. **Anti-Pattern: Financial Inconsistency** *Rule:* If `[Consistency_Model]` is set to Strict_ACID, flag any historical architectural proposals utilizing non-relational document or key-value stores without a heavy application-level abstraction layer.  
4. **Anti-Pattern: Regulatory Compliance Failure** *Rule:* If `[Regulatory_Scope]` is High_Risk, automatically fail any storage recommendation that lacks native support for row-level security, time-travel data retention, or localized data residency controls (e.g., GDPR data sovereignty constraints).

---

## 7\. The Builder's Log (Feedback Loop & Continuous Learning)

*This section is actively maintained by the Hands-On Engineering track to record real-world friction, benchmark thresholds, and "Lab" findings.*

* **`[Lab Update \- 2026-05-19]` \- Technical Note on Semi-Structured Data Performance:** Tested Snowflake's native \`VARIANT\` type handling on continuous stream ingest of high-volume JSON logs.  
  * *Finding:* While highly flexible, executing frequent ad-hoc deep nested queries across un-flattened \`VARIANT\` columns significantly inflates virtual warehouse compute times.  
  * *Pillar 2 Patch:* If a semi-structured schema has high-frequency read keys, add an automated rule triggering an alert to Pillar 1 (Ingestion) to materialize/flatten those specific keys into distinct columns during transformation before storage.  
* **[Lab Update - 2026-07-30 - Initial Architecture Audit]:**
  * *Baseline Grade:* B-
  * *Context:* Evaluated the current data_platform_project implementation against the framework rules.
  * *Findings & Friction:* PostgreSQL is a sensible PoC storage choice and keeps the platform simple, but staging-table-heavy analytics patterns could quickly become a bottleneck as data volume grows. Additional benchmarking is also still needed to validate whether warehouse-native execution will materially improve time-series workload performance.
  * *Recommended Remediation:* Separate analytical workloads from operational staging by introducing a dedicated warehouse-style layer or partitioned analytical tables.

