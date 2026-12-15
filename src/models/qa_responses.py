import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.models.test_case import TestCase


def _strip_json_fence(content: str) -> str:
    stripped = content.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if len(lines) >= 3:
            stripped = "\n".join(lines[1:-1]).strip()
    return stripped


class TestCaseBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    __test__ = False

    test_cases: list[TestCase] = Field(min_length=1)
    requirement_ids: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_requirement_traceability(self) -> "TestCaseBatch":
        for test_case in self.test_cases:
            if test_case.requirement_id not in self.requirement_ids:
                self.requirement_ids.append(test_case.requirement_id)
        return self


class StructuredQAResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    __test__ = False

    task: str = Field(min_length=1)
    data: dict[str, Any] = Field(default_factory=dict)


def parse_test_case_response(content: str) -> TestCaseBatch:
    try:
        payload = json.loads(_strip_json_fence(content))
    except json.JSONDecodeError as exc:
        raise ValueError("Test-case response is not valid JSON") from exc

    if isinstance(payload, list):
        payload = {"test_cases": payload}
    elif isinstance(payload, dict) and "test_case_id" in payload:
        payload = {"test_cases": [payload]}

    if not isinstance(payload, dict):
        raise ValueError("Test-case response must be a JSON object or array")

    return TestCaseBatch.model_validate(payload)


def parse_structured_response(task: str, content: str) -> StructuredQAResponse:
    try:
        payload = json.loads(_strip_json_fence(content))
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM response for '{task}' is not valid JSON") from exc

    if not isinstance(payload, dict):
        raise ValueError(f"LLM response for '{task}' must be a JSON object")

    payload.setdefault("task", task)
    payload.setdefault("data", {})
    if not isinstance(payload["data"], dict):
        payload["data"] = {"result": payload["data"]}
    return StructuredQAResponse.model_validate(payload)
