from pathlib import Path
import pytest

from src.core.skill_loader import SkillLoader


def test_list_and_load_skill(tmp_path: Path):
    folder = tmp_path / "example"
    folder.mkdir()
    content = "---\nname: example\ndescription: An example skill for testing.\n---\n# Example\n"
    (folder / "SKILL.md").write_text(content, encoding="utf-8")
    loader = SkillLoader(tmp_path)
    assert loader.list_skills() == ["example"]
    assert loader.load_skill("example") == content


def test_list_skills_is_sorted_and_ignores_invalid_skills(tmp_path: Path):
    for name in ("zeta", "alpha"):
        folder = tmp_path / name
        folder.mkdir()
        content = (
            f"---\nname: {name}\n"
            f"description: {name.title()} skill for testing.\n---\n# {name.title()}\n"
        )
        (folder / "SKILL.md").write_text(content, encoding="utf-8")

    invalid = tmp_path / "invalid"
    invalid.mkdir()
    (invalid / "SKILL.md").write_text("# Missing frontmatter", encoding="utf-8")

    assert SkillLoader(tmp_path).list_skills() == ["alpha", "zeta"]


def test_missing_skills_directory_returns_empty(tmp_path: Path):
    assert SkillLoader(tmp_path / "missing").list_skills() == []


def test_missing_skill_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        SkillLoader(tmp_path).load_skill("missing")


def test_invalid_skill_name_rejected(tmp_path: Path):
    with pytest.raises(ValueError):
        SkillLoader(tmp_path).load_skill("../outside")


def test_skill_name_must_match_directory(tmp_path: Path):
    folder = tmp_path / "folder-name"
    folder.mkdir()
    (folder / "SKILL.md").write_text(
        "---\nname: different-name\ndescription: A mismatched skill name.\n---\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="does not match"):
        SkillLoader(tmp_path).load_skill("folder-name")


def test_skill_requires_description(tmp_path: Path):
    folder = tmp_path / "example"
    folder.mkdir()
    (folder / "SKILL.md").write_text(
        "---\nname: example\n---\n# Example\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="description"):
        SkillLoader(tmp_path).load_skill("example")
