from pydantic import BaseModel, Field, field_validator
from typing import Literal


class TestCase(BaseModel):
    __test__ = False

    test_case_id: str = Field(min_length=1)
    requirement_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    preconditions: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)
    test_data: dict = Field(default_factory=dict)
    expected_result: str = Field(min_length=1)
    priority: Literal["Low", "Medium", "High", "Critical"] = "Medium"
    test_type: Literal[
        "Functional",
        "Integration",
        "API",
        "UI",
        "Security",
        "Performance",
        "Accessibility",
    ] = "Functional"
    scenario_type: Literal["positive", "negative", "boundary", "risk"] = "positive"
    source: str = "user-story"
    assumptions: list[str] = Field(default_factory=list)

    @field_validator("preconditions", "steps", "assumptions", mode="before")
    @classmethod
    def normalize_string_lists(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return [stripped] if stripped else []
        return value

    @field_validator("test_data", mode="before")
    @classmethod
    def normalize_test_data(cls, value: object) -> object:
        if not isinstance(value, list):
            return value

        normalized: dict[str, object] = {}
        for index, item in enumerate(value):
            if not isinstance(item, dict):
                normalized[str(index)] = item
                continue

            name = item.get("name") or item.get("title")
            if name is not None:
                normalized[str(name)] = item.get(
                    "value",
                    item.get("description", ""),
                )
            else:
                normalized[str(index)] = item
        return normalized

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_priority(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            mapping = {
                "low": "Low",
                "medium": "Medium",
                "normal": "Medium",
                "high": "High",
                "critical": "Critical",
            }
            return mapping.get(normalized, value)
        return value

    @field_validator("test_type", mode="before")
    @classmethod
    def normalize_test_type(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            mapping = {
                "functional": "Functional",
                "integration": "Integration",
                "api": "API",
                "ui": "UI",
                "security": "Security",
                "performance": "Performance",
                "accessibility": "Accessibility",
                "positive": "Functional",
                "negative": "Functional",
                "boundary": "Functional",
                "risk": "Functional",
                "user acceptance test": "Functional",
                "uat": "Functional",
            }
            return mapping.get(normalized, value)
        return value

    @field_validator("scenario_type", mode="before")
    @classmethod
    def normalize_scenario_type(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            mapping = {
                "positive": "positive",
                "negative": "negative",
                "boundary": "boundary",
                "risk": "risk",
            }
            return mapping.get(normalized, value)
        return value
