# **AI Skill Blueprint: Pillar 1 – Data Ingestion & Processing**

**Classification:** Galatea Internal Advisory Framework  
**Track:** Architect Knowledge Base  
**Status:** Version 1.0 (Unified PoC Draft)

## **1\. System Objective**

Evaluate a client’s raw data sources, volume characteristics, and processing latency requirements to diagnose, validate, and recommend the optimal data ingestion and transformation architecture. This skill ensures pipelines are structurally resilient, cost-optimized, and built to handle data variety without brittle breaking points.

## **2\. The Discovery Protocol (AI Context Variables)**

To execute this skill, the AI Agent must extract or solicit the following standardized telemetry variables from client documentation, system logs, or stakeholder interviews:

* **\- `[Latency_Requirement]`** (Permitted Values: **\`Real_Time\`** / **\`Near_Real_Time\`** / **\`Acceptable_Delay\`**): Immediate analysis/action need vs. minute-level granularity vs. historical batch reporting.  
* **\- `[Source_System_Type]`** (Permitted Values: **\`Transactional_DB\`** / **\`SaaS_API\`** / **\`IoT_Stream\`** / **\`Unstructured_Files\`**): The upstream engine generating raw data inputs.  
* **\- `[Volume_Velocity]`** (Permitted Values: **\`High_Surge_Bursty\`** / **\`Steady_Predictable\`**): Sudden, dramatic spikes in data throughput vs. uniform, flat data arrival patterns.  
* **\- `[Schema_Stability]`** (Permitted Values: **\`Fluid_Schema_Drift\`** / **\`Static_Strict\`**): Upstream fields/formats change unexpectedly vs. firmly locked table structures.  
* **\- `[Transformation_Logic]`** (Permitted Values: **\`Complex_Heavy_Joins\`** / **\`Light_Sanitization\`**): Multi-step structural updates, schema mapping, and enrichments vs. basic text formatting.

## **3\. Core Logic Matrix (The Decision Routing Engine)**

* **\- STEP 1: Evaluate `[Latency_Requirement]`**  
  * **IF `[Latency_Requirement]`** is equal to **\`Real_Time\`**:  
    * Check **`[Source_System_Type]`**. If it matches **\`IoT_Stream\`** or **\`SaaS_API\`**, **RECOMMEND:** Streaming Ingestion Engine via Message Broker (e.g., Apache Kafka / AWS Kinesis).  
    * Proceed to **PROCESSING_METHOD_CHECK**.  
  * **ELSE IF `[Latency_Requirement]`** is equal to **\`Near_Real_Time\`**:  
    * Check **`[Source_System_Type]`**. If it matches **\`Transactional_DB\`**, **RECOMMEND:** Change Data Capture (CDC) Ingestion (e.g., Debezium / AWS DMS).  
    * **ELSE: RECOMMEND:** Micro-batching.  
    * Proceed to **PROCESSING_METHOD_CHECK**.  
  * **ELSE IF `[Latency_Requirement]`** is equal to **\`Acceptable_Delay\`**:  
    * **RECOMMEND:** Scheduled Batch Ingestion (e.g., Fivetran / AWS Glue).  
    * Proceed to **PROCESSING_METHOD_CHECK**.  
* **\- STEP 2: Evaluate PROCESSING_METHOD_CHECK**  
  * **IF `[Transformation_Logic]`** is equal to **\`Complex_Heavy_Joins\` AND `[Schema_Stability]`** is equal to **\`Static_Strict\`**:  
    * **RECOMMEND:** ELT (Extract, Load, Transform) methodology leveraging Cloud Warehouse compute power.  
  * **ELSE:**  
    * **RECOMMEND:** ETL (Extract, Transform, Load) methodology to sanitize and mask data in-flight before target storage landing.

## **Pillar-Specific Decision Points**

The shared template handles the generic scoring and penalty logic; this pillar adds the ingestion-specific routing heuristics that materially change the recommendation:

* Prefer streaming ingestion when latency is `Real_Time` and the source is `IoT_Stream` or `SaaS_API`.
* Use CDC or micro-batching for `Near_Real_Time` workloads, especially when the source is a transactional database.
* Choose `ELT` when transformations are complex and the schema is stable; choose `ETL` when data must be sanitized or masked before landing.
* For bursty real-time workloads, add partitioned brokers and consumer-group scaling; for fluid schemas, use a schema-agnostic landing zone.

## **4\. Operational Constraints & Access Optimization**

This section applies performance sub-infrastructure configurations based on processing volume and velocity metrics.

* **IF `[Volume_Velocity]` \== \`High_Surge_Bursty\` AND `[Latency_Requirement]` \== \`Real_Time\` :** Enforce a decoupled message buffering layer (such as Apache Kafka partitions) to act as an ingestion shock absorber, scaling streaming consumer groups to prevent thread starvation or message drop.  
* **IF `[Schema_Stability]` \== \`Fluid_Schema_Drift\` :** Mandate a schema-agnostic landing zone (such as an unstructured object store or Snowflake VARIANT staging area) paired with automated mapping logic to process modified payloads into isolated tables without breaking active pipelines.

## **5\. Regulatory & Compliance Gate**

This section evaluates compliance rules directly at the ingestion perimeter.

* **IF `[Source_System_Type]` natively interacts with PII or highly regulated datasets:** Enforce automated data cleansing and mask fields (e.g., tokenizing Account Numbers, trimming unneeded fields) in-flight during the transformation phase before the data drops into permanent physical disk storage.

## **6\. Architectural Guardrails & Anti-Patterns**

Hard-coded runtime boundaries to instantly fail unsafe or misaligned ingestion architectures.

* **Anti-Pattern 1: Streaming for Reporting**  
  * **Rule:** Never design an expensive, resource-intensive real-time streaming pipeline (**Real_Time**) if the core business requirement is purely static, end-of-day reconciliation or historical reporting where latency delays are acceptable.  
* **Anti-Pattern 2: Monolithic ETL Servers**  
  * **Rule:** Avoid traditional intermediate ETL processing servers for heavy scaling transformations on massive enterprise data frames. If **`[Transformation_Logic]`** is heavy, enforce cloud-native **ELT** to leverage the modern, distributed parallel scaling power of the cloud data warehouse.

## **7\. The Builder's Log (Feedback Loop & Continuous Learning)**

This section is actively maintained by the Hands-On Engineering track to record real-world friction, benchmark thresholds, and "Lab" findings.

* **[Lab Update - 2026-07-30 - Initial Architecture Audit]:**
  * *Baseline Grade:* B
  * *Context:* Evaluated the current data_platform_project implementation against the framework rules.
  * *Findings & Friction:* The current implementation already demonstrates a working batch ELT pattern, but it still lacks resilient retry logic and structured error handling around ingestion failures. There is also value in benchmarking nested JSON parsing performance across AWS Glue and Snowflake-native ELT staging.
  * *Recommended Remediation:* Introduce idempotent retry policies and alert-driven failure handling for each ingestion step so transient issues do not stall or corrupt downstream data loads.

