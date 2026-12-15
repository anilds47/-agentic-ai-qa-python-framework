---
name: failure-analysis
description: Diagnoses observed QA failures by separating evidence, hypotheses and unresolved information.
---
# Failure Analysis

## Purpose
Analyze an observed failure and provide evidence-based classification and diagnostic next steps.

## Execution Workflow
1. Inspect the complete error, relevant stack trace and captured artifacts.
2. Compare expected and observed behavior.
3. Review screenshots, DOM, request/response data and environment state when available.
4. Separate direct observations from hypotheses.
5. Classify the likely failure category: product, automation, test data, dependency or environment.
6. State confidence and identify missing evidence.
7. Recommend the smallest safe next diagnostic action.

## Input Contract
- `failure_evidence`: Logs, stack traces, screenshots or structured results.
- Optional `test_case`: Approved expected behavior.
- Optional `environment`: Runtime and dependency details.
- Optional `artifacts`: Paths or references to evidence.

## Output Contract
Return:
- `observations`
- `expected_result`
- `observed_result`
- `hypotheses`
- `classification`
- `confidence`
- `missing_evidence`
- `next_diagnostic_step`
- `regression_recommendation`

## Quality Gates
- Facts and hypotheses are separately labeled.
- No root cause is asserted without evidence.
- Sensitive values are excluded or redacted.
- Classification distinguishes product, automation, test-data and environment failures.
- Recommendations do not execute destructive actions.
