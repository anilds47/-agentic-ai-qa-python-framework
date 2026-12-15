
import ast
import re
import requests
from pathlib import Path


class UIGenerator:

    def __init__(self):
        self.output_dir = Path("tests/ui")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.ollama_url = "http://127.0.0.1:11434/api/chat"
        self.model = "qwen2.5:3b"

    def generate(self, requirement: str):

        # Identify feature name from requirement
        feature = self.get_feature_name(requirement)

        prompt = f"""
You are an expert Python Playwright automation engineer.

Requirement: {requirement}

Generate a complete Python Playwright pytest test class.

Rules:
1. Class name must be Test{feature.title()}.
2. Use Playwright sync API.
3. Use pytest Page fixture.
4. Create positive and negative test methods.
5. Use meaningful test names.
6. Return only Python code.
7. Do not include markdown fences.
8. Use placeholder URL and locators if application details are missing.
9. Import only modules used by the generated test.
"""

        response = requests.post(
            self.ollama_url,
            json={
                "model": self.model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()

        generated_code = response.json()["message"]["content"]
        generated_code = self._extract_python_code(generated_code)

        if "class Test" not in generated_code:
            raise ValueError("Ollama did not generate a test class.")

        if "def test_" not in generated_code:
            raise ValueError("No pytest test methods generated.")

        try:
            ast.parse(generated_code)
        except SyntaxError as exc:
            raise ValueError("Ollama generated invalid Python syntax.") from exc

        # Create feature-specific Python file
        file_path = self.output_dir / f"{feature}.py"

        file_path.write_text(generated_code, encoding="utf-8")

        print(f"\nGenerated class: Test{feature.title()}")
        print(f"Generated file: {file_path}")

        return file_path

    @staticmethod
    def _extract_python_code(response_text: str) -> str:
        """Extract a Python block from an LLM response without executing it."""
        fenced = re.search(
            r"```(?:python)?\s*\n(.*?)```",
            response_text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if fenced:
            return fenced.group(1).strip()

        return re.sub(
            r"^```(?:python)?\s*|\s*```$",
            "",
            response_text.strip(),
            flags=re.IGNORECASE,
        )

    def get_feature_name(self, requirement: str):

        text = requirement.lower()

        known_features = [
            "add to cart",
            "cart",
            "payment",
            "login",
            "registration",
            "checkout",
            "search",
            "profile"
        ]

        for feature in known_features:
            if feature in text:
                return "cart" if feature in {"add to cart", "cart"} else feature

        words = re.findall(r"[a-zA-Z0-9]+", text)
        return words[1] if len(words) > 1 else "generated"
