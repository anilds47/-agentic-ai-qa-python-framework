import re
from pathlib import Path
from typing import Any

import yaml


_SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class SkillLoader:
    """Discovers and loads Agent Skills from .github/skills."""

    def __init__(self, skills_directory: str | Path = ".github/skills"):
        self.skills_directory = Path(skills_directory)

    def list_skills(self) -> list[str]:
        if not self.skills_directory.is_dir():
            return []

        discovered: list[str] = []
        for path in self.skills_directory.glob("*/SKILL.md"):
            skill_name = path.parent.name
            try:
                content = path.read_text(encoding="utf-8")
                metadata = self._parse_frontmatter(content)
                self._validate_metadata(skill_name, metadata)
            except (OSError, UnicodeDecodeError, ValueError, yaml.YAMLError):
                continue
            discovered.append(skill_name)
        return sorted(discovered)

    def load_skill(self, skill_name: str) -> str:
        self._validate_skill_name(skill_name)

        path = self.skills_directory / skill_name / "SKILL.md"
        if not path.is_file():
            raise FileNotFoundError(f"Skill not found: {skill_name}")

        content = path.read_text(encoding="utf-8")
        metadata = self._parse_frontmatter(content)
        self._validate_metadata(skill_name, metadata)
        return content

    def _validate_skill_name(self, skill_name: str) -> None:
        if not isinstance(skill_name, str) or not _SKILL_NAME_PATTERN.fullmatch(skill_name):
            raise ValueError("Invalid skill name")

    def _parse_frontmatter(self, content: str) -> dict[str, Any]:
        lines = content.splitlines()
        if not lines or lines[0].strip() != "---":
            raise ValueError("SKILL.md must start with YAML frontmatter")

        try:
            end_index = lines.index("---", 1)
        except ValueError as exc:
            raise ValueError("SKILL.md frontmatter is not closed") from exc

        frontmatter = yaml.safe_load("\n".join(lines[1:end_index]))
        if not isinstance(frontmatter, dict):
            raise ValueError("SKILL.md frontmatter must be a YAML mapping")
        return frontmatter

    def _validate_metadata(self, directory_name: str, metadata: dict[str, Any]) -> None:
        name = metadata.get("name")
        description = metadata.get("description")

        if not isinstance(name, str):
            raise ValueError("Skill frontmatter name must be a string")
        self._validate_skill_name(name)
        if name != directory_name:
            raise ValueError(
                f"Skill name '{name}' does not match directory '{directory_name}'"
            )

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Skill frontmatter description must be a string")
        if len(description) > 1024:
            raise ValueError("Skill frontmatter description exceeds 1024 characters")
