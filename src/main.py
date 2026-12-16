
import argparse
from collections.abc import Sequence

from src.core.orchestrator import QAOrchestrator
from src.services.test_case_generator import TestCaseGenerator


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description="Agentic AI QA Automation")

    parser.add_argument(
        "--task",
        required=True,
        choices=[
            "test-cases",
            "ui-automation",
            "api-testing",
            "api-automation",
        ],
    )
    parser.add_argument(
        "--requirement",
        help="Requirement text or user story",
    )
    parser.add_argument(
        "--input-file",
        action="append",
        default=[],
        help="Requirement input file; may be repeated",
    )
    parser.add_argument(
        "--export-excel",
        help="Export test cases to this .xlsx path",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> None:
    """Run the selected QA workflow from command-line arguments."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.task == "test-cases":
        if not args.requirement and not args.input_file:
            parser.error(
                "test-cases requires --requirement or --input-file"
            )
        if args.export_excel and not args.export_excel.lower().endswith(".xlsx"):
            parser.error("--export-excel must end with .xlsx")

        generator = TestCaseGenerator(QAOrchestrator())
        if args.export_excel:
            batch, destination = generator.generate_and_export(
                args.export_excel,
                user_story=args.requirement or "",
                input_files=args.input_file,
            )
            print(f"\nExported test cases: {destination}")
        else:
            batch = generator.generate(
                user_story=args.requirement or "",
                input_files=args.input_file,
            )
            print(batch.model_dump_json(indent=2))
        return

    if not args.requirement:
        parser.error("--requirement is required for this task")
    if args.input_file:
        parser.error("--input-file is only supported for test-cases")
    if args.export_excel:
        parser.error("--export-excel is only supported for test-cases")

    orchestrator = QAOrchestrator()
    result = orchestrator.execute(
        task=args.task,
        requirement=args.requirement,
    )
    print("\nGenerated Output:")
    print(result)


if __name__ == "__main__":
    main()
