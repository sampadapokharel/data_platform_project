# Shared Decision Framework Template

## Purpose

This template provides a reusable decision structure for architecture skills so each pillar can apply consistent routing logic for recommendation quality, cost awareness, and tradeoff evaluation.

## 1. Decision Flow

1. **Collect Inputs**
   * Gather the required telemetry variables for the pillar.
   * Normalize any free-form values into the allowed vocabulary.

2. **Apply Hard Gates**
   * Eliminate options that violate mandatory constraints.
   * Mandatory constraints may include latency, consistency, compliance, residency, or security requirements.

3. **Score Feasible Options**
   * Score each remaining option on a weighted rubric.
   * Recommended scoring dimensions:
     * Performance/Latency
     * Compliance/Security
     * Scalability/Resilience
     * Cost Awareness
     * Operational Complexity
   * Use a simple 1–5 scale per dimension.

4. **Apply Penalty Rules**
   * Add penalties for options that are technically viable but operationally risky.
   * Examples: high migration cost, weak observability, high maintenance burden, stale cache risk, or poor recoverability.

5. **Return Recommendation with Tradeoffs**
   * Output the winning option, the runner-up, and the tradeoff being accepted.
   * Include a short rationale explaining why the selected option was preferred.

## 2. Dynamic Weighting Model

The framework should support dynamic weights rather than a single hard-coded model.

### 2.1 Pillar Weight Presets

Each pillar should define a recommended weight preset that reflects its decision priorities:

- **Ingestion & Processing:** Performance/Latency 0.30, Scalability/Resilience 0.25, Compliance/Security 0.20, Cost Awareness 0.15, Operational Complexity 0.10
- **Storage & Persistence:** Compliance/Security 0.25, Scalability/Resilience 0.25, Performance/Latency 0.20, Cost Awareness 0.15, Operational Complexity 0.15
- **Management & Governance:** Compliance/Security 0.35, Scalability/Resilience 0.20, Performance/Latency 0.10, Cost Awareness 0.10, Operational Complexity 0.25
- **Access & Acceleration:** Performance/Latency 0.35, Cost Awareness 0.20, Scalability/Resilience 0.20, Compliance/Security 0.15, Operational Complexity 0.10
- **Consumption & Analytics:** Compliance/Security 0.25, Performance/Latency 0.20, Scalability/Resilience 0.15, Cost Awareness 0.15, Operational Complexity 0.25

These presets should be treated as defaults that can be overridden by a specific scenario when needed.

The framework should support dynamic weights rather than a single hard-coded model.

### 2.1 Inputs

The scoring engine should accept:

- a set of weighting values for each evaluation dimension
- an optional per-pillar override map
- a default fallback weighting model when no override is supplied

### 2.2 Default Weighting Model

A balanced default weighting model is:

- Performance/Latency: 30%
- Compliance/Security: 25%
- Scalability/Resilience: 20%
- Cost Awareness: 15%
- Operational Complexity: 10%

### 2.3 Override Mechanism

Each pillar may override the default weights when its context warrants a different balance. For example:

- Ingestion may place more weight on Performance/Latency and Scalability/Resilience.
- Governance may place more weight on Compliance/Security and Operational Complexity.
- Access/Acceleration may place more weight on Performance/Latency and Cost Efficiency.

The override structure should be simple and explicit, such as:

```text
weights = {
  "Performance/Latency": 0.35,
  "Compliance/Security": 0.25,
  "Scalability/Resilience": 0.20,
  "Cost Awareness": 0.15,
  "Operational Complexity": 0.05
}
```

### 2.4 Scoring Rule

The final score for each option should be computed as:

score = sum(weight_i * rating_i)

where each rating is normalized to a 1–5 scale and the weights sum to 1.0.

## 3. Scoring Rubric

Each evaluation dimension should use a consistent 1–5 scale so scoring is interpretable and repeatable.

### 3.1 Score Definitions

- **1 – Poor Fit**: The option clearly fails the requirement, introduces major risk, or creates a weak match for the use case.
- **2 – Weak Fit**: The option partly meets the requirement but has meaningful gaps, notable drawbacks, or significant operational concerns.
- **3 – Adequate Fit**: The option satisfies the requirement but with notable tradeoffs, moderate cost, or manageable complexity.
- **4 – Strong Fit**: The option meets the requirement well, with only minor drawbacks and a generally favorable balance of cost, risk, and usability.
- **5 – Excellent Fit**: The option strongly satisfies the requirement with low risk, good efficiency, and minimal friction.

### 3.2 Dimension Guidance

- **Performance/Latency**: 1 = unacceptable response time, 3 = acceptable but not ideal, 5 = clearly meets or exceeds the target latency.
- **Compliance/Security**: 1 = weak or missing controls, 3 = baseline controls present, 5 = strong controls and clear regulatory fit.
- **Scalability/Resilience**: 1 = brittle under growth or failure, 3 = reasonable scaling behavior, 5 = strong growth and recovery posture.
- **Cost Awareness**: 1 = high cost or poor cost-to-value ratio, 3 = reasonable cost, 5 = strong value for the expected workload.
- **Operational Complexity**: 1 = difficult to operate or maintain, 3 = manageable complexity, 5 = straightforward to run and support.

### 3.3 Penalty Examples

- Non-compliance with residency or privacy rules
- Latency mismatch for required response times
- Unacceptable cost for the expected workload size
- Poor fit for strict consistency or ledger semantics
- Weak recovery strategy or observability
- Excessive operational burden for the team

## 4. Decision Worksheet

For each evaluation, the skill should be able to capture a lightweight worksheet that shows how a recommendation was formed.

### 4.1 Worksheet Structure

```text
Scenario Name: <name>
Pillar: <pillar name>
Weight Preset: <preset or override>

Inputs:
- <telemetry variable>: <value>
- <telemetry variable>: <value>

Hard Gates:
- Pass / Fail: <constraint>
- Pass / Fail: <constraint>

Scores:
- Performance/Latency: <1-5>
- Compliance/Security: <1-5>
- Scalability/Resilience: <1-5>
- Cost Awareness: <1-5>
- Operational Complexity: <1-5>

Penalties:
- <penalty name>
- <penalty name>

Result:
- Primary Recommendation: <option>
- Alternative Recommendation: <option>
- Final Rationale: <short explanation>
```

This worksheet should be used as the basis for the final recommendation output and can be stored as part of the architecture review artifact.

## 5. Explainability and Traceability

Every recommendation should be traceable back to the inputs, hard gates, scores, penalties, and weight preset that were applied.

### 5.1 Required Trace Fields

Each recommendation should capture:

- the input values used
- the hard gates that were passed or failed
- the scores assigned per dimension
- the reason for each score
- the penalties applied
- the final weighted result and rationale

### 5.2 Why This Matters

Traceability makes the framework easier to review, easier to debug, and easier to improve over time. It also helps prevent opaque recommendations that cannot be defended.

## 6. Output Format

Each skill should return a standardized recommendation block with:

- **Primary Recommendation**
- **Alternative Recommendation**
- **Score Breakdown** by dimension
- **Penalties Applied**
- **Why the Primary Recommendation Won**
- **Key Tradeoff**
- **Mandatory Controls or Constraints**
- **Weight Preset Used**

A simple output structure could be:

```text
Trace:
  - Inputs: <values>
  - Hard Gates: <passed/failed list>
  - Scores: <dimension scores with rationale>
  - Penalties: <applied penalties>
  - Final Rationale: <why the option won>
```

For a broader library of examples and validation cases, see [decision_scenarios_and_validation.md](decision_scenarios_and_validation.md).

```text
Primary Recommendation: <option>
Alternative Recommendation: <option>
Score Breakdown:
  - Performance/Latency: <score>
  - Compliance/Security: <score>
  - Scalability/Resilience: <score>
  - Cost Awareness: <score>
  - Operational Complexity: <score>
Penalties Applied: <list>
Why it Won: <short rationale>
Key Tradeoff: <short tradeoff summary>
Mandatory Controls: <list>
Weight Preset Used: <pillar preset or override>
```
