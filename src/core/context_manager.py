from dataclasses import dataclass, field


@dataclass
class ConversationTurn:
    role: str
    content: str


class ContextManager:
    """Builds bounded, task-specific context for an Ollama request."""

    def __init__(self, max_turns: int = 20):
        if max_turns <= 0:
            raise ValueError("max_turns must be greater than zero")
        self.max_turns = max_turns
        self._turns: list[ConversationTurn] = []

    def add_turn(self, role: str, content: str) -> None:
        if role not in {"system", "user", "assistant"}:
            raise ValueError("Invalid conversation role")
        if not content.strip():
            raise ValueError("Conversation content cannot be empty")
        self._turns.append(ConversationTurn(role=role, content=content))
        del self._turns[:-self.max_turns]

    def build_messages(
        self,
        user_input: str,
        system_instructions: str,
    ) -> list[dict[str, str]]:
        if not user_input.strip():
            raise ValueError("User input cannot be empty")
        if not system_instructions.strip():
            raise ValueError("System instructions cannot be empty")

        messages: list[dict[str, str]] = [
            {"role": "system", "content": system_instructions},
        ]
        for turn in self._turns:
            if turn.role != "system":
                messages.append({"role": turn.role, "content": turn.content})
        messages.append({"role": "user", "content": user_input})
        return messages

    def record_exchange(self, user_input: str, assistant_output: str) -> None:
        self.add_turn("user", user_input)
        self.add_turn("assistant", assistant_output)

    def clear(self) -> None:
        self._turns.clear()

    @property
    def turns(self) -> tuple[ConversationTurn, ...]:
        return tuple(self._turns)
