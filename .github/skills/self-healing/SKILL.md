---
name: self-healing
description: Suggests evidence-based UI locator replacements while requiring human approval before source changes.
---
# Self-Healing

## Purpose
Diagnose a broken UI locator and propose a safer replacement for explicit human review.

## Execution Workflow
1. Capture the failing locator, action and relevant page evidence.
2. Inspect authorized DOM, accessibility or screenshot evidence.
3. Compare role, accessible name, label, text context and stable attributes.
4. Reject candidate elements that are ambiguous or lack supporting evidence.
5. Propose a replacement locator and explain confidence.
6. Leave source unchanged until approval is recorded.
7. Recommend focused and regression tests after an approved change.

## Input Contract
- `failing_locator`: Selector or locator object.
- `failure_evidence`: Error, screenshot, DOM or accessibility snapshot.
- Optional `element_role`
- Optional `accessible_name`
- Optional `page_context`

## Output Contract
Return:
- `failure_summary`
- `candidate_locators`
- `selected_candidate`
- `confidence`
- `supporting_evidence`
- `rejected_candidates`
- `required_approval`
- `validation_plan`

## Quality Gates
- Source files are never modified silently.
- Failed assertions are not bypassed.
- Ambiguous matches are rejected.
- Confidence includes concrete evidence.
- Regression execution is approved and limited to the relevant scope.
