from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from src.core.orchestrator import QAOrchestrator


def test_orchestrator_validates_test_case_json(tmp_path):
    orchestrator = QAOrchestrator(
        model="model-a",
        base_url="http://127.0.0.1:11434",
        skills_directory=tmp_path,
    )
    orchestrator.llm = Mock()
    orchestrator.llm.generate.return_value = """[
        {
            "test_case_id": "TC-001",
            "requirement_id": "REQ-001",
            "title": "Valid login",
            "steps": ["Submit valid credentials"],
            "expected_result": "The user is signed in"
        }
    ]"""
    for skill_name in ("requirement-analysis", "test-case-generation"):
        folder = tmp_path / skill_name
        folder.mkdir()
        (folder / "SKILL.md").write_text(
            f"---\nname: {skill_name}\n"
            f"description: {skill_name} skill.\n"
            "---\n# Skill\n",
            encoding="utf-8",
        )

    result = orchestrator.run("test-cases", "A registered user can sign in.")

    assert '"test_case_id": "TC-001"' in result
    orchestrator.llm.generate.assert_called_once()
    assert orchestrator.llm.generate.call_args.kwargs["json_mode"] is True


def test_orchestrator_rejects_invalid_test_case_json(tmp_path):
    orchestrator = QAOrchestrator(
        model="model-a",
        base_url="http://127.0.0.1:11434",
        skills_directory=tmp_path,
    )
    orchestrator.llm = Mock()
    orchestrator.llm.generate.return_value = "not json"

    for skill_name in ("requirement-analysis", "test-case-generation"):
        folder = tmp_path / skill_name
        folder.mkdir()
        (folder / "SKILL.md").write_text(
            f"---\nname: {skill_name}\n"
            f"description: {skill_name} skill.\n"
            "---\n# Skill\n",
            encoding="utf-8",
        )

    with pytest.raises(ValueError, match="not valid JSON"):
        orchestrator.run("test-cases", "A registered user can sign in.")


def test_orchestrator_rejects_missing_test_case_fields(tmp_path):
    orchestrator = QAOrchestrator(
        model="model-a",
        base_url="http://127.0.0.1:11434",
        skills_directory=tmp_path,
    )
    orchestrator.llm = Mock()
    orchestrator.llm.generate.return_value = '{"test_cases":[{"title":"Incomplete"}]}'

    for skill_name in ("requirement-analysis", "test-case-generation"):
        folder = tmp_path / skill_name
        folder.mkdir()
        (folder / "SKILL.md").write_text(
            f"---\nname: {skill_name}\n"
            f"description: {skill_name} skill.\n"
            "---\n# Skill\n",
            encoding="utf-8",
        )

    with pytest.raises(ValidationError):
        orchestrator.run("test-cases", "A registered user can sign in.")


@pytest.mark.parametrize("task", ["api-testing", "api-automation"])
def test_orchestrator_routes_api_tasks_to_api_testing(
    task: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    orchestrator = QAOrchestrator()
    run = Mock(return_value='{"task": "api-testing", "data": {}}')
    monkeypatch.setattr(orchestrator, "run", run)

    result = orchestrator.execute(task, "Test GET /api/users pagination.")

    assert result == '{"task": "api-testing", "data": {}}'
    run.assert_called_once_with(
        "api-testing",
        "Test GET /api/users pagination.",
    )
