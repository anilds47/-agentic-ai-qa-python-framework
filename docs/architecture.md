# Architecture
Copilot customization lives under `.github/`. The Python runtime explicitly loads selected
`.github/skills/*/SKILL.md` files and supplies them as Ollama context. Copilot agents, prompts,
instructions and Python runtime orchestration are related but distinct systems.

## Runtime layers
- `src/core/`: client, context, routing, agent registry and orchestration
- `src/models/`: Pydantic input and response contracts
- `src/services/`: document ingestion, test-case generation and Excel export
- `src/agents/`: runtime specialist package boundary
- `src/utils/`: shared utilities

The task router selects relevant Agent Skills and a specialist agent. The orchestrator supplies
bounded context and validates generated JSON with Pydantic before returning it. Generated code
and automation changes require human approval and are never executed automatically.

The Ollama client permits loopback HTTP endpoints and HTTPS endpoints. Remote HTTP endpoints are
rejected because requirement text and screenshots may contain sensitive data.
