---
name: test-case-generation
description: Generates focused, measurable and traceable manual test cases from approved requirement analysis.
---
# Test Case Generation

## Purpose
Generate concise manual test cases linked to approved requirement conditions.

## Execution Workflow
1. Consume the approved requirement analysis output.
2. Apply equivalence partitioning and boundary value analysis where relevant.
3. Generate positive, negative, validation and risk-based cases.
4. Keep each case independent and focused on one behavior.
5. Define preconditions, synthetic test data, executable steps and a measurable expected result.
6. Mark assumptions and unresolved requirements separately.

## Input Contract
- `requirement_analysis`: Structured requirement summary and test conditions.
- Optional `existing_test_cases`: Cases to avoid duplicating.
- Optional `test_levels`: Functional, integration, API or other requested levels.

## Output Contract
Return JSON-serializable test cases using:
- `test_case_id`
- `requirement_id`
- `title`
- `preconditions`
- `steps`
- `test_data`
- `expected_result`
- `priority`
- `test_type`

## Quality Gates
- Every case has a requirement ID and measurable expected result.
- Positive and relevant negative or boundary cases are represented.
- Duplicate scenarios are removed.
- Synthetic data is used.
- Missing business rules are recorded as open questions, not inferred.
