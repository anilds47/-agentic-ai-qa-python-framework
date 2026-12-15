---
name: requirement-analysis
description: Analyzes requirements and acceptance criteria to produce traceable, testable conditions without inventing business behavior.
---
# Requirement Analysis

## Purpose
Convert a user story, requirement or specification into a traceable set of testable conditions.

## Execution Workflow
1. Extract the actor, goal, preconditions and stated acceptance criteria.
2. Separate functional behavior from quality, security, accessibility and operational risks.
3. Identify positive, negative, boundary, validation and state-transition conditions.
4. Assign stable requirement identifiers to source statements.
5. Separate confirmed facts, assumptions and open questions.
6. Highlight missing information that changes the expected result.

## Input Contract
- `requirement`: Plain text, document excerpt or user story.
- Optional `requirement_id`: Existing identifier.
- Optional `context`: Approved domain constraints and environment information.

## Output Contract
Return structured data with:
- `requirement_summary`
- `requirement_ids`
- `actors`
- `preconditions`
- `acceptance_criteria`
- `test_conditions`
- `risks`
- `assumptions`
- `open_questions`

## Quality Gates
- Every testable condition maps to a requirement identifier.
- No acceptance criterion is invented.
- Assumptions are explicitly labeled.
- Open questions identify information that is required to define expected behavior.
- Ambiguous inputs remain ambiguous; do not guess.
