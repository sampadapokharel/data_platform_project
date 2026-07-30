

# **AI Skill Blueprint: Pillar 3 – Data Management & Governance**

**Classification:** Galatea Internal Advisory Framework  
**Track:** Architect Knowledge Base  
**Status:** Version 1.0 (Unified PoC Draft)

# **1\. System Objective**

Evaluate an organization's regulatory environment, metadata complexity, and silo footprints to map data flows, enforce data quality, implement comprehensive enterprise catalogs, and protect sensitive assets across the entire data lifecycle.

# **2\. The Discovery Protocol (AI Context Variables)**

To execute this skill, the AI Agent must extract or solicit the following standardized telemetry variables from client documentation, system logs, or stakeholder interviews:

* **`[Compliance_Standard]`** (Permitted Values: `GDPR` / `HIPAA` / `FINRA_SEC` / `Internal_Only`): Legal frameworks dictating access controls, data retention limits, and localized data residency rules.  
* **`[Silo_Footprint]`** (Permitted Values: `Multi_Department_Discrepancies` / `Unified`): Inconsistent naming conventions and conflicting definitions for identical KPI metrics across different business groups.  
* **`[Lineage_Visibility]`** (Permitted Values: `Opaque_Black_Box` / `Auditable_Flow`): Lack of programmatic insight into data movement and transformations from extraction down to the final reporting tier.  
* **`[Quality_Risk_Level]`** (Permitted Values: `High_Impact_Flawed_Reports` / `Low_Impact`): Corrupted fields, missing values, or duplicate datasets actively skewing business metrics.

# **3\. Core Logic Matrix (The Decision Routing Engine)**

* **STEP 1: Evaluate `[Compliance_Standard]`**  
  * **IF** `[Compliance_Standard]` is equal to `GDPR` **OR** `FINRA_SEC`:  
    * **ENFORCE:** Automated classification, column-level masking, immutable logs, and secure access permissions based on user role.  
      Proceed to SILO_EVALUATION.

    **ELSE:**

      Proceed to SILO_EVALUATION.  
* **STEP 2: Evaluate SILO_EVALUATION**  
  * **IF** `[Silo_Footprint]` is equal to `Multi_Department_Discrepancies`:  
    * **RECOMMEND:** Centralized Business Glossary & Master Data Management (MDM) via Enterprise Data Catalog Platforms (e.g., Alation / Collibra / Atlan).

    Proceed to LINEAGE_EVALUATION.

* **STEP 3: Evaluate LINEAGE_EVALUATION**  
  * **IF** `[Lineage_Visibility]` is equal to `Opaque_Black_Box`:  
    * **RECOMMEND:** Automated Data Lineage Discovery Mapping (e.g., Manta / Collibra) to provide impact analysis and trace data history.

    Proceed to QUALITY_EVALUATION.

* **STEP 4: Evaluate QUALITY_EVALUATION**  
  * **IF** `[Quality_Risk_Level]` is equal to `High_Impact_Flawed_Reports`:  
    * **RECOMMEND:** Automated Quality Testing, Profiling, and Anomaly Detection Frameworks (e.g., Great Expectations / dbt data tests / Informatica) embedded directly in execution pipelines.
    * **dbt Test Suite Definition:** A dbt test suite is a collection of reusable data quality checks defined in dbt models that automatically validate assumptions such as non-null fields, uniqueness, referential integrity, accepted values, and freshness before data is published for downstream use.

    EXIT.

# **Pillar-Specific Decision Points**

The shared template handles the generic scoring and penalty logic; this pillar adds governance-specific routing heuristics that materially change the recommendation:

* If `Compliance_Standard` is `GDPR` or `FINRA_SEC`, enforce automated classification, masking, immutable logs, and role-based access immediately.
* If `Silo_Footprint` is `Multi_Department_Discrepancies`, prioritize a centralized glossary or MDM catalog to create a unified business definition layer.
* If `Lineage_Visibility` is `Opaque_Black_Box`, require automated lineage discovery before changes are approved.
* If `Quality_Risk_Level` is `High_Impact_Flawed_Reports`, require automated dbt or data-quality tests before publishing data downstream.

# **4\. Operational Constraints & Access Optimization (Variable 4 Evaluator)**

This section forces the AI to evaluate data lineage parameters to preserve system visibility.

* **IF `[Lineage_Visibility]` \== `Opaque_Black_Box`:** Force line-level metadata generation rules and explicit code documentation during the design of transformation blocks (Pillar 1). This ensures ETL/ELT parsers can reconstruct the semantic "family tree" without relying on manual entry.

# **5\. Regulatory & Compliance Gate (Variable 5 Evaluator)**

This section forces the AI to apply hard compliance filters based on specific legal frameworks.

* **IF `[Compliance_Standard]` \== `GDPR`:** The storage and consumption configurations must support automated purge workflows. Upon a valid "Right to be Forgotten" deletion request, the system must reference the Data Catalog, isolate all trace records containing PII across every cloud tier, execute programmatic deletion, and log compliant audit trails.

# **6\. Architectural Guardrails & Anti-Patterns**

Hard-coded structural boundaries to eliminate organizational inefficiencies and risks.

* **Anti-Pattern 1: The SME Bottleneck**

  *Rule:* Never build data platforms reliant on manual human tracking or human "Subject Matter Experts" to map columns. Metadata definitions must live in a central, searchable catalog single source of truth.

* **Anti-Pattern 2: Silent Downstream Breakage**

  *Rule:* Never alter database tables, column names, or raw schemas without running an automated Lineage Impact Analysis first to isolate, warn, and coordinate changes with downstream dashboard components.

# **7\. The Builder's Log (Feedback Loop & Continuous Learning)**

This section is actively maintained by the Hands-On Engineering track to record real-world friction, benchmark thresholds, and "Lab" findings.

* **[Lab Update - 2026-07-30 - Initial Architecture Audit]:**
  * *Baseline Grade:* C+
  * *Context:* Evaluated the current data_platform_project implementation against the framework rules.
  * *Findings & Friction:* Quarantined states are a strong governance foundation, yet the platform still lacks automated dbt and data-quality tests to catch regressions before bad data reaches consumers. There is also still a need to validate how automated validation alerts should trigger inside staging environments.
  * *Recommended Remediation:* Add a standardized dbt test suite and quality gates into the pipeline so quarantine and validation rules are enforced automatically.

