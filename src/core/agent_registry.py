from dataclasses import dataclass


@dataclass(frozen=True)
class AgentDefinition:
    name: str
    description: str
    responsibilities: tuple[str, ...]


class AgentRegistry:
    """Registry of specialist QA personas used by the orchestrator."""

    AGENTS = {
        "QA Architect": AgentDefinition(
            name="QA Architect",
            description="Plans and reviews the Agentic AI QA architecture.",
            responsibilities=("architecture", "quality-gates", "traceability"),
        ),
        "Test Engineer": AgentDefinition(
            name="Test Engineer",
            description="Analyzes requirements and creates traceable test cases.",
            responsibilities=("requirement-analysis", "test-design"),
        ),
        "QA Reviewer": AgentDefinition(
            name="QA Reviewer",
            description="Reviews evidence, coverage and failure classifications.",
            responsibilities=("failure-analysis", "test-execution", "test-reporting"),
        ),
        "Automation Engineer": AgentDefinition(
            name="Automation Engineer",
            description="Plans safe UI automation and locator recovery.",
            responsibilities=("ui-automation", "self-healing"),
        ),
        "API Test Engineer": AgentDefinition(
            name="API Test Engineer",
            description="Designs REST API test scenarios and pytest guidance.",
            responsibilities=("api-testing",),
        ),
    }

    def get(self, name: str) -> AgentDefinition:
        try:
            return self.AGENTS[name]
        except KeyError as exc:
            raise ValueError(f"Unknown agent: {name}") from exc

    def list_names(self) -> tuple[str, ...]:
        return tuple(sorted(self.AGENTS))
