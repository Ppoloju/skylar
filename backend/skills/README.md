# Skills

Reusable instruction packs. One folder per skill, `skills/<name>/SKILL.md`, in the
shape ADR-006 adopted from the agentskills.io convention. An agent names the packs it
uses in its `AGENTS.md` (`skills: [cite-sources]`), and
`skylar_agents.skills.load_agent_skills` loads them for that agent.

```markdown
---
name: cite-sources
description: Use whenever an answer makes a claim that came from a page
allowed_tools: [web_search, fetch_page]
---
Give every factual claim a source, where the claim is made.
```

- The front matter is `name`, `description` and an optional `allowed_tools`; the body
  is the instructions. `skylar_agents/skills.py` checks all of it with a Pydantic model
  that forbids unknown fields, so a typo cannot quietly change how an agent behaves.
- The folder name must match `name`, so a pack is found by the name an agent uses.
- `allowed_tools` only narrows: it must be a subset of the loading agent's own `tools`.
  A pack can never add a tool, and the permission gate still checks every call.
- A skill is instructions, not code. Importing a pack from another ecosystem needs a
  security review first (Part 4, Section 12.5).
