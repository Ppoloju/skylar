# Prompts

Prompts are files, not strings buried in Python. Each file is one version of one
prompt, named `<name>.v<version>.md`, and loaded with `core.prompts.load_prompt`.

- `chat.v1.md` is the system prompt for a chat turn.
- `research-queries.v1.md` turns a question into search queries.
- `research-answer.v1.md` answers from fetched web sources, citing them as `[n]`.
- `agent-loop.v3.md` is the prompt the loop uses: it proposes one tool call as
  JSON or answers, and leads with worked calls and worked answers, because
  `llama3.2:1b` ignored the same rules written as prose. It also says that tool
  results arrive as quoted data. `v4` adds an arithmetic example, but it measured
  worse with `scripts/agent_loop_eval.py` (3/5 cases against v3's 4/5) and the 1B
  still called `clock` for general knowledge, so the loop stays on v3. `v1` and
  `v2` are kept too: each is the prompt one live 1B run used, and the diffs show
  what was tried against it.
- To change behaviour, add the next version (`chat.v2.md`) and point the code at
  it; do not edit a version that has already been used. A diff then shows exactly
  which prompt changed.
- Names are lowercase letters, digits, `-` and `_` only. The loader rejects
  anything else, so a name can never address a file outside this folder.
- Never put secrets, tokens or personal data in a prompt file: prompts are in Git.
