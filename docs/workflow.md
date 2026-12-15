# Initial workflow
1. User supplies a requirement or QA task.
2. CLI selects a task workflow.
3. Orchestrator loads only relevant skills.
4. Ollama receives skill instructions and user input.
5. Response is displayed for human review.

## Test-case workflow
1. Accept requirement text or PDF, DOCX, XLSX and screenshot inputs.
2. Extract document text or attach screenshot data to a vision-capable Ollama model.
3. Load requirement-analysis and test-case-generation skills.
4. Generate positive, negative, boundary and relevant risk scenarios.
5. Validate JSON and requirement IDs with Pydantic.
6. Export validated cases to Excel or return structured JSON.

## Quality gates
- Requirements are linked to stable requirement IDs.
- Ambiguities remain explicit.
- Assumptions and open questions are not converted into business facts.
- Synthetic test data is used.
- Execution success is reported only from observed evidence.
- Spreadsheet formula prefixes are neutralized before export.
