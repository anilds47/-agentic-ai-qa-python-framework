from pathlib import Path

from src.core.orchestrator import QAOrchestrator
from src.models.qa_responses import TestCaseBatch, parse_test_case_response
from src.services.document_ingestion import ingest_inputs
from src.services.test_case_export import export_test_cases_excel


class TestCaseGenerator:
    """Generates validated, traceable test cases from text and file inputs."""

    __test__ = False

    def __init__(self, orchestrator: QAOrchestrator):
        self.orchestrator = orchestrator

    def generate(
        self,
        user_story: str = "",
        input_files: list[str | Path] | None = None,
    ) -> TestCaseBatch:
        sections: list[str] = []
        images: list[str] = []

        if user_story.strip():
            sections.append(f"[Source: user-story]\n{user_story.strip()}")

        if input_files:
            extracted, extracted_images = ingest_inputs(input_files)
            sections.append(extracted)
            images.extend(extracted_images)

        if not sections:
            raise ValueError("Provide a user story or at least one input file")

        prompt = (
            "Generate structured QA test cases from the following source material.\n"
            "Analyze requirements and identify positive, negative and boundary scenarios "
            "where applicable.\n"
            "Do not invent acceptance criteria or expected behavior.\n"
            "Maintain requirement IDs and mark assumptions and open questions.\n"
            "Use synthetic test data only.\n"
            "Return JSON with test_cases, requirement_ids, assumptions and open_questions.\n\n"
            + "\n\n".join(sections)
        )
        result = self.orchestrator.run("test-cases", prompt, images=images)
        return parse_test_case_response(result)

    def generate_and_export(
        self,
        output_path: str | Path,
        user_story: str = "",
        input_files: list[str | Path] | None = None,
    ) -> tuple[TestCaseBatch, Path]:
        batch = self.generate(user_story=user_story, input_files=input_files)
        destination = export_test_cases_excel(batch.test_cases, output_path)
        return batch, destination
