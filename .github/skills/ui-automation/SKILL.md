---
name: ui-automation
description: Plans safe Selenium or Playwright UI automation for approved test cases without executing or modifying code without authorization.
---
# UI Automation

## Purpose
Produce a human-reviewed UI automation plan or code proposal consistent with the existing framework.

## Execution Workflow
1. Inspect the existing framework conventions and approved test cases.
2. Identify the page, user action, control and observable result.
3. Prefer role, accessible name, label and stable attributes over fragile selectors.
4. Define explicit waits and assertion points.
5. Follow existing Page Object Model and fixture conventions.
6. Include synthetic test data and avoid secrets in source or output.
7. Recommend screenshots or logs only for supported, authorized environments.

## Input Contract
- `approved_test_case`: Structured test case.
- Optional `framework`: Selenium or Playwright.
- Optional `existing_patterns`: Relevant page objects, fixtures or helpers.
- Optional `target_environment`: Authorized non-production environment.

## Output Contract
Return:
- `framework_selection`
- `page_and_control_map`
- `locator_strategy`
- `implementation_plan`
- `assertions`
- `wait_strategy`
- `cleanup_steps`
- `human_review_items`

## Quality Gates
- Generated code is a proposal until explicitly approved.
- Destructive operations and credential use are excluded.
- Locators are stable and accessibility-focused where available.
- Expected behavior is traceable to the approved test case.
- Evidence and failure handling are documented.
