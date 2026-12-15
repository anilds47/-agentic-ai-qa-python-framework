---
name: test-execution
description: Plans approved test runs and summarizes results using only observed execution evidence.
---
# Test Execution

## Purpose
Plan and report an authorized test run without overstating evidence or coverage.

## Execution Workflow
1. Confirm scope, environment, configuration, credentials and authorization.
2. Verify test data, dependencies and rollback or cleanup requirements.
3. Execute only the approved test selection.
4. Capture command, timestamp, result, logs and available artifacts.
5. Classify passed, failed, skipped and blocked outcomes from actual output.
6. Separate execution records from analysis and recommendations.

## Input Contract
- `test_selection`: Approved test IDs or test suite.
- `environment`: Authorized execution environment.
- Optional `test_data`: Synthetic setup and cleanup instructions.
- Optional `run_configuration`: Framework, browser, timeout or reporting settings.

## Output Contract
Return:
- `run_summary`
- `executed_test_ids`
- `counts`
- `artifacts`
- `failed_tests`
- `skipped_tests`
- `blocked_tests`
- `limitations`

## Quality Gates
- Scope and authorization are documented.
- Counts originate from execution output.
- Missing evidence is marked as unavailable.
- No pass claim is made for unexecuted or blocked tests.
- Cleanup and sensitive-data handling are documented.
