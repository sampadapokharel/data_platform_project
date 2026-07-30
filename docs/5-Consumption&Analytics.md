# **Consumption & Analytics**

Classification: Galatea Internal Advisory Framework  
Track: Architect Knowledge Base  
Status: Version 1.0 (Unified PoC Draft)

## **1\. System Objective**

Evaluate end-user personas, analytical goals, and query delivery requirements to establish clear, secure, and governed access layers. This skill ensures clean, analytics-ready data structures are accessible to the organization without creating conflicting calculation silos.

## **2\. The Discovery Protocol (AI Context Variables)**

To execute this skill, the AI Agent must extract or solicit the following standardized telemetry variables from client documentation, system logs, or stakeholder interviews:

* `[Primary_Consumer]` (Permitted Values: `Business_Executive` / `Data_Scientist` / `External_Application`): Non-technical consumers vs. exploratory code-heavy model developers vs. downstream programmatic systems.  
* `[Analytics_Mode]` (Permitted Values: `Descriptive` / `Diagnostic` / `Predictive` / `Prescriptive`): Explaining past history vs. root-cause tracking vs. forecasting future trends vs. running optimization recommendation engines.  
* `[KPI_Consistency_Need]` (Permitted Values: `Enterprise_Wide` / `Isolated_Departmental`): Unified definition matching required globally across all screens vs. a localized single-use view.  
* `[Query_Interface_Need]` (Permitted Values: `Natural_Language` / `Standard_SQL` / `BI_Visuals`): Interacting via simple plain-English queries vs. raw database scripting vs. interactive click dashboards.

## **3\. Core Logic Matrix (The Decision Routing Engine)**

* STEP 1: Evaluate `[Primary_Consumer]`  
  * IF `[Primary_Consumer]` is equal to `Business_Executive`:  
    * Check `[Query_Interface_Need]`. If it matches `BI_Visuals`, RECOMMEND: Enterprise BI/Visualization Platforms (e.g., Tableau / Power BI / Looker / Superset).  
    * ELSE IF `[Query_Interface_Need]` is equal to `Natural_Language`, RECOMMEND: Generative AI Natural-Language-to-SQL (NL2SQL) Semantic Search Agent.  
    * Proceed to SEMANTIC_CHECK.  
  * ELSE IF `[Primary_Consumer]` is equal to `Data_Scientist`:  
    * **RECOMMEND:** Advanced Data Science Workspace Notebooks supporting parallel scripting (e.g., Databricks Workspace / Jupyter / Spark environments).  
    * Proceed to SEMANTIC_CHECK.  
  * ELSE IF `[Primary_Consumer]` is equal to `External_Application`:  
    * **RECOMMEND:** RESTful Data Services APIs or semantic web endpoints to export clean datasets.  
    * EXIT.  
* **STEP 2: Evaluate SEMANTIC_CHECK**  
  * IF `[KPI_Consistency_Need]` is equal to `Enterprise_Wide`:  
    * **RECOMMEND:** Implement a centralized, standalone Semantic Layer platform (e.g., LookML / dbt Metrics / AtScale) explicitly separating core metric logic from visualization code.  
  * EXIT.

## **Pillar-Specific Decision Points**

The shared template handles the generic scoring and penalty logic; this pillar adds analytics-specific routing heuristics that materially change the recommendation:

* For `Business_Executive` users with `BI_Visuals`, use enterprise BI tools; for `Natural_Language`, prefer an NL2SQL or semantic-search experience.
* For `Data_Scientist` users, provide notebook-based analysis environments that support parallel scripting.
* If `KPI_Consistency_Need` is `Enterprise_Wide`, use a centralized semantic layer instead of dashboard-local metric logic.
* For mixed-access environments, enforce RBAC and column-level masking at the semantic or dataset boundary.

## **4\. Operational Constraints & Access Optimization (Variable 4 Evaluator)**

This section forces design criteria tailored to client consumption types.

* IF `[Primary_Consumer]` \== `Business_Executive` AND `[Analytics_Mode]` \== `Descriptive`: Mandate explicit visualization guidelines: dashboards must prioritize clear storytelling, interactive drill-down options, and custom view filters over layout performance densities, ensuring views do not overwhelm the consumer with raw data noise.

## **5\. Regulatory & Compliance Gate (Variable 5 Evaluator)**

This section forces role-based security directly at the application delivery boundary.

* IF `[Primary_Consumer]` involves mixed access permissions across corporate tiers: Enforce strict Role-Based Access Control (RBAC) and column-level data masking directly at the semantic or dataset boundary layer. This securely filters or anonymizes personal identifiers (PII) automatically based on the caller's logged-in profile credentials before rendering metrics.

## **6\. Architectural Guardrails & Anti-Patterns**

Hard-coded logic block to eliminate data fragmentation and dashboard abandonment.

* **Anti-Pattern 1: The Dashboard Graveyard**  
  * *Rule:* Never design major metrics inside individual, disconnected business reports. If `[KPI_Consistency_Need]` is `Enterprise_Wide`, metric logic must live inside a shared semantic layer. Otherwise, disparate departments will inevitably present conflicting data numbers, derailing key strategy sessions into arguments over data reconciliation.  
* **Anti-Pattern 2: Self-Service Sprawl**  
  * *Rule:* Do not launch advanced exploratory analytical platforms without establishing matching employee training and clear documentation modules. Lacking proper data literacy framework guidance leads to broken queries, severe user adoption drops, and bloated, unoptimized cloud compute billing.

## **7\. The Builder's Log (Feedback Loop & Continuous Learning)**

This section is actively maintained by the Hands-On Engineering track to record real-world friction, benchmark thresholds, and "Lab" findings.

* **[Lab Update - 2026-07-30 - Initial Architecture Audit]:**
  * *Baseline Grade:* B
  * *Context:* Evaluated the current data_platform_project implementation against the framework rules.
  * *Findings & Friction:* Metrics are centralized cleanly in views, which supports consistency, but the analytics layer still lacks a formal dbt or semantic layer structure for long-term governance and reuse. Query-response benchmarking is also still needed for Power BI direct-to-warehouse patterns versus semantic-model abstractions.
  * *Recommended Remediation:* Define a dbt-based metrics layer or semantic model to standardize KPI logic and make downstream reporting more maintainable.

