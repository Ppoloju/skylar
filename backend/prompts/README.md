# Prompts

Prompts are files, not strings buried in Python. Each file is one version of one
prompt, named `<name>.v<version>.md`, and loaded with `core.prompts.load_prompt`.

- `chat.v1.md` is the system prompt for a chat turn.
- `research-queries.v1.md` turns a question into search queries.
- `research-answer.v1.md` answers from fetched web sources, citing them as `[n]`.
- `agent-loop.v1.md` tells the model how to propose one tool call as JSON, or
  answer, and that tool results arrive as quoted data.
- To change behaviour, add the next version (`chat.v2.md`) and point the code at
  it; do not edit a version that has already been used. A diff then shows exactly
  which prompt changed.
- Names are lowercase letters, digits, `-` and `_` only. The loader rejects
  anything else, so a name can never address a file outside this folder.
- Never put secrets, tokens or personal data in a prompt file: prompts are in Git.
