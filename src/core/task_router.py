from dataclasses import dataclass


@dataclass(frozen=True)
class TaskRoute:
    task: str
    agent_name: str
    skill_names: tuple[str, ...]
    response_type: str


class TaskRouter:
    """Routes a supported QA task to an agent, skills and response contract."""

    ROUTES = {
        "test-cases": TaskRoute(
            task="test-cases",
            agent_name="Test Engineer",
            skill_names=("requirement-analysis", "test-case-generation"),
            response_type="test-cases",
        ),
        "failure-analysis": TaskRoute(
            task="failure-analysis",
            agent_name="QA Reviewer",
            skill_names=("failure-analysis",),
            response_type="json-object",
        ),
        "ui-automation": TaskRoute(
            task="ui-automation",
            agent_name="Automation Engineer",
            skill_names=("ui-automation",),
            response_type="json-object",
        ),
        "api-testing": TaskRoute(
            task="api-testing",
            agent_name="API Test Engineer",
            skill_names=("api-testing",),
            response_type="json-object",
        ),
        "test-execution": TaskRoute(
            task="test-execution",
            agent_name="QA Reviewer",
            skill_names=("test-execution",),
            response_type="json-object",
        ),
        "test-reporting": TaskRoute(
            task="test-reporting",
            agent_name="QA Reviewer",
            skill_names=("test-reporting",),
            response_type="json-object",
        ),
        "self-healing": TaskRoute(
            task="self-healing",
            agent_name="Automation Engineer",
            skill_names=("self-healing",),
            response_type="json-object",
        ),
    }

    def resolve(self, task: str) -> TaskRoute:
        try:
            return self.ROUTES[task]
        except KeyError as exc:
            supported = ", ".join(sorted(self.ROUTES))
            raise ValueError(
                f"Unsupported task: {task}. Supported tasks: {supported}"
            ) from exc

    def supported_tasks(self) -> tuple[str, ...]:
        return tuple(sorted(self.ROUTES))
