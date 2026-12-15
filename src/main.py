
import argparse

from src.core.orchestrator import QAOrchestrator


def main():

    parser = argparse.ArgumentParser(
        description="Agentic AI QA Automation"
    )

    parser.add_argument(
        "--task",
        required=True,
        choices=["ui-automation", "api-automation"]
    )

    parser.add_argument(
        "--requirement",
        required=True
    )

    args = parser.parse_args()

    orchestrator = QAOrchestrator()

    result = orchestrator.execute(
        task=args.task,
        requirement=args.requirement
    )

    print("\nGenerated Output:")
    print(result)


if __name__ == "__main__":
    main()
