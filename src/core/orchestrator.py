
from pathlib import Path

from src.core.agent_registry import AgentRegistry
from src.core.context_manager import ContextManager
from src.core.llm_client import OllamaClient
from src.core.skill_loader import SkillLoader
from src.core.task_router import TaskRouter
from src.generators.ui_generator import UIGenerator
from src.models.qa_responses import (
    parse_structured_response,
    parse_test_case_response,
)


class QAOrchestrator:
    """
    Main orchestrator for Agentic AI QA.

    Routes user requirements to the appropriate QA generator.
    """

    def __init__(
        self,
        model: str = "qwen2.5:3b",
        base_url: str = "http://127.0.0.1:11434",
        skills_directory: str | Path = ".github/skills",
    ) -> None:
        self.llm = OllamaClient(model=model, base_url=base_url)
        self.skill_loader = SkillLoader(skills_directory)
        self.task_router = TaskRouter()
        self.agent_registry = AgentRegistry()
        self.context_manager = ContextManager()
        self.ui_generator = UIGenerator()

    def run(
        self,
        task: str,
        requirement: str,
        images: list[str] | None = None,
    ) -> str:
        """Run a routed QA task and validate the generated response."""
        route = self.task_router.resolve(task)
        agent = self.agent_registry.get(route.agent_name)
        skill_contents = [
            self.skill_loader.load_skill(skill_name)
            for skill_name in route.skill_names
        ]
        responsibilities = ", ".join(agent.responsibilities)
        system_instructions = (
            f"Agent: {agent.name}\n"
            f"{agent.description}\n"
            f"Responsibilities: {responsibilities}\n\n"
            "Selected skills:\n"
            + "\n\n".join(skill_contents)
        )
        messages = self.context_manager.build_messages(
            requirement,
            system_instructions,
        )
        result = self.llm.generate(
            requirement,
            "",
            messages,
            images=images,
            json_mode=True,
        )

        if route.response_type == "test-cases":
            parse_test_case_response(result)
        elif route.response_type == "json-object":
            parse_structured_response(task, result)
        else:
            raise ValueError(f"Unsupported response type: {route.response_type}")

        return result

    def execute(self, task: str, requirement: str):
        """
        Execute a QA task.

        Args:
            task: Task type, e.g. ui-automation
            requirement: User's testing requirement

        Returns:
            Generated test file path
        """

        if not requirement or not requirement.strip():
            raise ValueError("Requirement cannot be empty.")

        task = task.strip().lower()
        requirement = requirement.strip()

        print("\n====================================")
        print("       AGENTIC AI QA ORCHESTRATOR")
        print("====================================")
        print(f"Task        : {task}")
        print(f"Requirement : {requirement}")
        print("====================================\n")

        if task == "ui-automation":
            return self._execute_ui_automation(requirement)

        elif task == "api-automation":
            return self._execute_api_automation(requirement)

        else:
            raise ValueError(f"Unsupported task: {task}")

    def _execute_ui_automation(self, requirement: str):
        """
        Generate feature-specific Playwright UI test files.
        """

        print("[ORCHESTRATOR] Starting UI automation generation...")

        generated_file = self.ui_generator.generate(requirement)

        if not generated_file:
            raise RuntimeError("UI test generation failed.")

        generated_file = Path(generated_file)

        if not generated_file.exists():
            raise FileNotFoundError(
                f"Generated test file not found: {generated_file}"
            )

        print("\n[ORCHESTRATOR] UI test generation completed.")
        print(f"[ORCHESTRATOR] Generated file: {generated_file}")

        return generated_file

    def _execute_api_automation(self, requirement: str):
        """
        API generator integration point.

        Connect your APIGenerator here when it is implemented.
        """

        raise NotImplementedError(
            "API automation generator has not been connected yet."
        )
