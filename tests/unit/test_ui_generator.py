"""Tests for UI automation script generation."""

import ast
from pathlib import Path
from unittest.mock import Mock

import pytest

from src.generators.ui_generator import UIGenerator


def test_generate_extracts_valid_python_and_uses_cart_filename(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    response = Mock()
    response.json.return_value = {
        "message": {
            "content": """```python
import pytest

class TestCart:
    def test_add_product(self, page):
        pass
```

This explanation is not Python.
"""
        }
    }
    monkeypatch.setattr(
        "src.generators.ui_generator.requests.post",
        Mock(return_value=response),
    )

    generator = UIGenerator()
    generator.output_dir = tmp_path
    output = generator.generate("user add the product in add to cart.")

    assert output == tmp_path / "cart.py"
    ast.parse(output.read_text(encoding="utf-8"))


def test_generate_rejects_invalid_python(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    response = Mock()
    response.json.return_value = {
        "message": {
            "content": """```python
class TestCart:
    def test_add_product(
```
"""
        }
    }
    monkeypatch.setattr(
        "src.generators.ui_generator.requests.post",
        Mock(return_value=response),
    )

    generator = UIGenerator()
    generator.output_dir = tmp_path

    with pytest.raises(ValueError, match="invalid Python syntax"):
        generator.generate("add product to cart")
