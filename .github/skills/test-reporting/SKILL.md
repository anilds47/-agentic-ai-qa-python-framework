---
name: test-reporting
description: Produces factual QA summaries from actual execution evidence and requirement traceability data.
---
# Test Reporting

## Purpose
Summarize execution outcomes and traceability without fabricating coverage or pass counts.

## Execution Workflow
1. Collect execution records and requirement-to-test mappings.
2. Calculate totals only from actual test records.
3. Identify failed, skipped, blocked and unexecuted requirements.
4. Link or reference available evidence and artifacts.
5. Separate measured results from risks and recommendations.
6. Document missing data and reporting limitations.

## Input Contract
- `execution_records`: Actual test outputs.
- `requirement_mapping`: Requirement IDs linked to test IDs.
- Optional `defect_records`: Verified issue references.
- Optional `artifacts`: Evidence paths or links.

## Output Contract
Return:
- `summary`
- `measured_counts`
- `requirement_status`
- `failed_tests`
- `blocked_tests`
- `evidence_links`
- `limitations`
- `risks`
- `recommendations`

## Quality Gates
- Pass rates and counts come only from execution records.
- Defect counts come only from verified records.
- Untested requirements are identified, not assumed covered.
- Every evidence reference is available or marked missing.
- Limitations and exclusions are clearly stated.
