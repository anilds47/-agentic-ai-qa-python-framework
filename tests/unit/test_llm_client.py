from unittest.mock import Mock, patch

import pytest
import requests

from src.core.llm_client import (
    OllamaClient,
    OllamaResponseError,
    OllamaTimeoutError,
)


def _response(payload: dict, status_code: int = 200) -> Mock:
    response = Mock()
    response.status_code = status_code
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    if status_code >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(
            f"HTTP {status_code}"
        )
    return response


def test_generate_posts_chat_request_and_returns_content():
    response = _response({"message": {"content": "validated output"}})

    with patch("src.core.llm_client.requests.post", return_value=response) as post:
        content = OllamaClient("model-a", timeout_seconds=30).generate(
            "test prompt",
            "system prompt",
        )

    assert content == "validated output"
    request = post.call_args
    assert request.kwargs["timeout"] == 30
    assert request.kwargs["json"]["messages"][0]["role"] == "system"


def test_generate_accepts_explicit_context_messages():
    response = _response({"message": {"content": "{}"}})
    messages = [
        {"role": "system", "content": "system"},
        {"role": "assistant", "content": "previous"},
        {"role": "user", "content": "current"},
    ]

    with patch("src.core.llm_client.requests.post", return_value=response) as post:
        OllamaClient("model-a").generate("unused", "", messages)

    assert post.call_args.kwargs["json"]["messages"] == messages


def test_generate_requests_json_format():
    response = _response({"message": {"content": "{}"}})

    with patch("src.core.llm_client.requests.post", return_value=response) as post:
        OllamaClient("model-a").generate(
            "test prompt",
            json_mode=True,
        )

    assert post.call_args.kwargs["json"]["format"] == "json"


def test_generate_includes_vision_images_in_user_message():
    response = _response({"message": {"content": "{}"}})

    with patch("src.core.llm_client.requests.post", return_value=response) as post:
        OllamaClient("qwen2.5vl:3b").generate(
            "Analyze this screenshot",
            "",
            images=["base64-image-data"],
        )

    message = post.call_args.kwargs["json"]["messages"][1]
    assert message["images"] == ["base64-image-data"]


def test_generate_raises_typed_timeout_error():
    with patch(
        "src.core.llm_client.requests.post",
        side_effect=requests.Timeout("timed out"),
    ):
        with pytest.raises(OllamaTimeoutError, match="timed out"):
            OllamaClient("model-a", timeout_seconds=12).generate("prompt")


def test_generate_raises_response_error_for_http_status():
    with patch(
        "src.core.llm_client.requests.post",
        return_value=_response({}, status_code=503),
    ):
        with pytest.raises(OllamaResponseError, match="HTTP 503"):
            OllamaClient("model-a").generate("prompt")


def test_generate_404_identifies_missing_model():
    with patch(
        "src.core.llm_client.requests.post",
        return_value=_response({}, status_code=404),
    ):
        with pytest.raises(OllamaResponseError, match="ollama pull model-a"):
            OllamaClient("model-a").generate("prompt")


def test_generate_rejects_unexpected_payload():
    response = _response({"unexpected": "format"})

    with patch("src.core.llm_client.requests.post", return_value=response):
        with pytest.raises(OllamaResponseError, match="Unexpected response format"):
            OllamaClient("model-a").generate("prompt")


def test_generate_rejects_empty_content():
    response = _response({"message": {"content": "   "}})

    with patch("src.core.llm_client.requests.post", return_value=response):
        with pytest.raises(OllamaResponseError, match="empty response"):
            OllamaClient("model-a").generate("prompt")


def test_non_positive_timeout_is_rejected():
    with pytest.raises(ValueError, match="greater than zero"):
        OllamaClient("model-a", timeout_seconds=0)


def test_remote_http_base_url_is_rejected():
    with pytest.raises(ValueError, match="must use HTTPS"):
        OllamaClient("model-a", base_url="http://ollama.example.com")


def test_loopback_http_base_url_is_allowed():
    client = OllamaClient("model-a", base_url="http://127.0.0.1:11434")
    assert client.base_url == "http://127.0.0.1:11434"


def test_remote_https_base_url_is_allowed():
    client = OllamaClient("model-a", base_url="https://ollama.example.com")
    assert client.base_url == "https://ollama.example.com"
