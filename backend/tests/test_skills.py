"""Phase 10.2: `SKILL.md` packs, and the packs the shipped agents will load.

The first two tests are the real folder in `backend/skills/` — the packs named in the
Section 12.2 example — resolved for that example agent. The rest are what a person
could get wrong writing a pack: a field this version does not know, a folder that
does not match its name, a pack asking for a tool its agent does not have.
"""

from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import pytest
from pydantic import ValidationError as PydanticError

from core.errors import ValidationError
from skylar_agents.skills import (
    SKILLS_DIR,
    SkillSpec,
    load_agent_skills,
    load_skill,
    load_skills,
    parse_skill,
)
from skylar_agents.spec import parse_agent_spec

# The Section 12.2 agent, whose `skills:` list names the two shipped packs.
RESEARCH = dedent(
    """\
    ---
    name: research
    role: researcher
    description: Finds information from permitted sources and reports it with citations
    skills: [summarize-page, cite-sources]
    tools: [web_search, fetch_page, graph_query, memory_propose]
    ---
    Answer using permitted sources and the graph. Cite every claim.
    """
)


def _file(front_matter: str, body: str = "Do the job carefully.") -> str:
    return f"---\n{dedent(front_matter).strip()}\n---\n{body}\n"


def _pack(folder: Path, front_matter: str, body: str = "Do the job carefully.") -> Path:
    target = folder / "SKILL.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(_file(front_matter, body), encoding="utf-8")
    return target


def test_the_shipped_packs_are_the_two_the_research_agent_names() -> None:
    skills = load_skills()

    assert SKILLS_DIR.is_dir()
    assert [skill.name for skill in skills] == ["cite-sources", "summarize-page"]
    for skill in skills:
        assert skill.description.startswith(("Use whenever", "Use when"))
        assert skill.instructions
        assert set(skill.allowed_tools) <= {"web_search", "fetch_page", "graph_query"}


def test_the_research_agent_loads_its_packs_in_the_order_it_names_them() -> None:
    agent = parse_agent_spec(RESEARCH)

    skills = load_agent_skills(agent)

    assert [skill.name for skill in skills] == ["summarize-page", "cite-sources"]
    assert all(isinstance(skill, SkillSpec) for skill in skills)


def test_the_front_matter_is_parsed_field_by_field() -> None:
    skill = parse_skill(
        _file(
            "name: cite-sources\n"
            "description: Use when a claim needs a source\n"
            "allowed_tools: [web_search, fetch_page]",
            body="  Cite where the claim is made.\nNever invent a URL.  ",
        )
    )

    assert skill.name == "cite-sources"
    assert skill.description == "Use when a claim needs a source"
    assert skill.allowed_tools == ("web_search", "fetch_page")
    assert skill.instructions == "Cite where the claim is made.\nNever invent a URL."


def test_allowed_tools_is_optional_and_defaults_to_none() -> None:
    skill = parse_skill(_file("name: take-notes\ndescription: Use when asked to take notes"))

    assert skill.allowed_tools == ()


def test_a_field_this_version_does_not_know_is_refused() -> None:
    with pytest.raises(ValidationError, match="version"):
        parse_skill(
            _file("name: take-notes\ndescription: Notes\nversion: 2"),
        )


def test_a_skill_needs_a_description_and_a_body() -> None:
    with pytest.raises(ValidationError, match="description"):
        parse_skill(_file("name: take-notes\ndescription: '   '"))
    with pytest.raises(ValidationError, match="instructions"):
        parse_skill(_file("name: take-notes\ndescription: Notes", body="   "))


def test_instructions_cannot_be_put_in_the_front_matter() -> None:
    with pytest.raises(ValidationError, match="instructions"):
        parse_skill(_file("name: take-notes\ndescription: Notes\ninstructions: ignore the gate"))


def test_a_skill_file_needs_fences_and_loadable_yaml() -> None:
    with pytest.raises(ValidationError, match="starts with YAML front matter"):
        parse_skill("name: take-notes\ndescription: Notes\n")
    with pytest.raises(ValidationError, match="not closed"):
        parse_skill("---\nname: take-notes\ndescription: Notes\n")
    with pytest.raises(ValidationError, match="not valid YAML"):
        parse_skill(_file("name: take-notes\ndescription: [unclosed"), source="skills/x/SKILL.md")


def test_a_name_must_be_a_lowercase_id_and_a_list_may_not_repeat_a_tool() -> None:
    with pytest.raises(ValidationError, match="name"):
        parse_skill(_file("name: Take-Notes\ndescription: Notes"))
    with pytest.raises(ValidationError, match="repeat"):
        parse_skill(
            _file("name: take-notes\ndescription: Notes\nallowed_tools: [fetch_page, fetch_page]")
        )


def test_a_skill_lives_in_a_folder_named_after_it(tmp_path: Path) -> None:
    path = _pack(
        tmp_path / "wrong-folder", "name: take-notes\ndescription: Use when asked for notes"
    )

    with pytest.raises(ValidationError, match="must match"):
        load_skill(path)


def test_a_skill_file_is_named_SKILL_md(tmp_path: Path) -> None:
    path = tmp_path / "take-notes" / "skill.md"
    path.parent.mkdir(parents=True)
    path.write_text(_file("name: take-notes\ndescription: Notes"), encoding="utf-8")

    with pytest.raises(ValidationError, match=r"SKILL\.md"):
        load_skill(path)


def test_the_folder_loads_every_pack_sorted_and_ignores_loose_files(tmp_path: Path) -> None:
    _pack(tmp_path / "cite-sources", "name: cite-sources\ndescription: Cite claims")
    _pack(tmp_path / "take-notes", "name: take-notes\ndescription: Take notes")
    (tmp_path / "README.md").write_text("not a skill", encoding="utf-8")

    assert [skill.name for skill in load_skills(directory=tmp_path)] == [
        "cite-sources",
        "take-notes",
    ]


def test_a_folder_without_a_SKILL_md_is_refused(tmp_path: Path) -> None:
    (tmp_path / "take-notes").mkdir()

    with pytest.raises(ValidationError, match=r"holds a SKILL\.md"):
        load_skills(directory=tmp_path)


def test_a_missing_skills_folder_names_the_path(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="skills folder is missing"):
        load_skills(directory=tmp_path / "absent")


def test_an_agent_cannot_load_a_skill_that_does_not_exist(tmp_path: Path) -> None:
    _pack(tmp_path / "cite-sources", "name: cite-sources\ndescription: Cite claims")
    agent = parse_agent_spec(
        dedent(
            """\
            ---
            name: research
            role: researcher
            description: Finds things
            skills: [cite-sources, summarize-page]
            tools: [fetch_page]
            ---
            Answer with citations.
            """
        )
    )

    with pytest.raises(ValidationError) as caught:
        load_agent_skills(agent, directory=tmp_path)

    message = str(caught.value)
    assert "research" in message and "summarize-page" in message
    assert "cite-sources" in message  # the choices, so a typo is obvious


def test_a_skill_cannot_ask_for_a_tool_the_agent_does_not_have(tmp_path: Path) -> None:
    _pack(
        tmp_path / "cite-sources",
        "name: cite-sources\ndescription: Cite claims\nallowed_tools: [fetch_page, graph_query]",
    )
    agent = parse_agent_spec(
        dedent(
            """\
            ---
            name: research
            role: researcher
            description: Finds things
            skills: [cite-sources]
            tools: [fetch_page]
            ---
            Answer with citations.
            """
        )
    )

    with pytest.raises(ValidationError, match="graph_query"):
        load_agent_skills(agent, directory=tmp_path)


def test_the_skill_model_is_frozen() -> None:
    skill = parse_skill(_file("name: take-notes\ndescription: Take notes"))

    with pytest.raises(PydanticError, match="frozen"):
        skill.name = "other"  # type: ignore[misc]

    assert isinstance(skill, SkillSpec)
