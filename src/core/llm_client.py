
from urllib.parse import urlsplit

import requests


class OllamaResponseError(Exception):
    """Raised when Ollama returns an invalid response."""


class OllamaTimeoutError(OllamaResponseError):
    """Raised when an Ollama request times out."""


class OllamaClient:

    def __init__(
        self,
        model: str = "qwen2.5:3b",
        base_url: str = "http://127.0.0.1:11434",
        timeout_seconds: float = 300,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be greater than zero")

        parsed_url = urlsplit(base_url)
        is_loopback = parsed_url.hostname in {"127.0.0.1", "localhost"}
        if parsed_url.scheme == "http" and not is_loopback:
            raise ValueError("Remote Ollama base URLs must use HTTPS")
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise ValueError("base_url must be a valid HTTP or HTTPS URL")

        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.timeout = timeout_seconds
        self.chat_url = f"{self.base_url}/api/chat"

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        context_messages: list[dict[str, str]] | None = None,
        images: list[str] | None = None,
        json_mode: bool = False,
    ) -> str:
        if context_messages is not None:
            messages = [dict(message) for message in context_messages]
        else:
            messages = []
            if system_prompt is not None:
                messages.append({
                    "role": "system",
                    "content": system_prompt,
                })
            messages.append({
                "role": "user",
                "content": prompt,
            })

        if images:
            user_messages = [
                message for message in messages if message.get("role") == "user"
            ]
            if user_messages:
                user_messages[-1]["images"] = images

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }
        if json_mode:
            payload["format"] = "json"

        try:
            response = requests.post(
                self.chat_url,
                json=payload,
                timeout=self.timeout_seconds,
            )

            if response.status_code == 404:
                raise OllamaResponseError(
                    f"Ollama model '{self.model}' was not found. "
                    f"Run 'ollama pull {self.model}'."
                )
            if response.status_code != 200:
                raise OllamaResponseError(
                    f"Ollama HTTP {response.status_code}: "
                    f"{response.text}"
                )

            response.raise_for_status()

            result = response.json()
        except requests.exceptions.Timeout as exc:
            raise OllamaTimeoutError("Ollama request timed out.") from exc
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response else None
            if status_code == 404:
                raise OllamaResponseError(
                    f"Ollama model '{self.model}' was not found. "
                    f"Run 'ollama pull {self.model}'."
                ) from exc
            raise OllamaResponseError(
                f"Ollama HTTP {status_code}: {exc}"
            ) from exc
        except requests.exceptions.ConnectionError as exc:
            raise OllamaResponseError(
                "Cannot connect to Ollama. Check whether Ollama is running."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise OllamaResponseError(
                f"Ollama request failed: {exc}"
            ) from exc

        message = result.get("message")
        if not isinstance(message, dict) or "content" not in message:
            raise OllamaResponseError("Unexpected response format")

        content = message["content"]
        if not isinstance(content, str) or not content.strip():
            raise OllamaResponseError("Ollama returned an empty response.")

        return content.strip()
