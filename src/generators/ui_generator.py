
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

        # Remove markdown fences
        generated_code = re.sub(
            r"^```(?:python)?\s*|\s*```$",
            "",
            generated_code.strip(),
            flags=re.IGNORECASE
        )

        if "class Test" not in generated_code:
            raise ValueError("Ollama did not generate a test class.")

        if "def test_" not in generated_code:
            raise ValueError("No pytest test methods generated.")

        # Create feature-specific Python file
        file_path = self.output_dir / f"{feature}.py"

        file_path.write_text(generated_code, encoding="utf-8")

        print(f"\nGenerated class: Test{feature.title()}")
        print(f"Generated file: {file_path}")

        return file_path

    def get_feature_name(self, requirement: str):

        text = requirement.lower()

        known_features = [
            "payment",
            "login",
            "registration",
            "checkout",
            "search",
            "profile"
        ]

        for feature in known_features:
            if feature in text:
                return feature

        words = re.findall(r"[a-zA-Z0-9]+", text)
        return words[1] if len(words) > 1 else "generated"
