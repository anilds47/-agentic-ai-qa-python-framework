---
name: api-testing
description: Designs traceable REST API test scenarios and pytest guidance for authorized, isolated environments.
---
# API Testing

## Purpose
Plan API coverage and pytest implementation guidance from an approved contract or specification.

## Execution Workflow
1. Confirm endpoint, method, request schema, response schema and authentication.
2. Confirm the authorized environment and test-data lifecycle.
3. Cover success, validation, authorization, boundary and relevant error scenarios.
4. Define status, header, schema and business-result assertions.
5. Plan setup, cleanup and isolated synthetic data.
6. Exclude destructive operations without explicit authorization.

## Input Contract
- `api_contract`: Endpoint documentation, OpenAPI content or request and response examples.
- Optional `environment`: Authorized test environment.
- Optional `authentication_model`: Non-secret authentication type and approved test account pattern.
- Optional `requirement_ids`: Traceability identifiers.

## Output Contract
Return:
- `endpoint_coverage`
- `request_cases`
- `response_assertions`
- `negative_cases`
- `test_data`
- `pytest_guidance`
- `dependencies`
- `cleanup`

## Quality Gates
- Environment and authorization are confirmed.
- Credentials and sensitive payloads are never included in logs or source proposals.
- Cases remain traceable to requirements or contract behavior.
- Cleanup and isolation are specified.
- Destructive requests require explicit approval.
