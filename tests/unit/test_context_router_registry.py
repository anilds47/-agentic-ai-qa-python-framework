import pytest

from src.core.agent_registry import AgentRegistry
from src.core.context_manager import ContextManager
from src.core.task_router import TaskRouter


def test_task_router_resolves_relevant_skills():
    route = TaskRouter().resolve("test-cases")

    assert route.agent_name == "Test Engineer"
    assert route.skill_names == (
        "requirement-analysis",
        "test-case-generation",
    )
    assert route.response_type == "test-cases"


@pytest.mark.parametrize(
    ("task", "skill"),
    [
        ("test-cases", "test-case-generation"),
        ("failure-analysis", "failure-analysis"),
        ("ui-automation", "ui-automation"),
        ("api-testing", "api-testing"),
        ("test-execution", "test-execution"),
        ("test-reporting", "test-reporting"),
        ("self-healing", "self-healing"),
    ],
)
def test_task_router_covers_supported_workflows(task: str, skill: str):
    route = TaskRouter().resolve(task)
    assert skill in route.skill_names


def test_task_router_rejects_unknown_task():
    with pytest.raises(ValueError, match="Unsupported task"):
        TaskRouter().resolve("unknown")


def test_agent_registry_returns_registered_specialist():
    agent = AgentRegistry().get("API Test Engineer")
    assert "api-testing" in agent.responsibilities


def test_context_manager_builds_bounded_messages():
    context = ContextManager(max_turns=2)
    context.record_exchange("first", "answer")
    context.record_exchange("second", "answer")

    messages = context.build_messages("third", "system")

    assert messages[0] == {"role": "system", "content": "system"}
    assert len(messages) <= 5
    assert messages[-1] == {"role": "user", "content": "third"}


def test_context_manager_rejects_empty_input():
    with pytest.raises(ValueError, match="cannot be empty"):
        ContextManager().build_messages("", "system")
