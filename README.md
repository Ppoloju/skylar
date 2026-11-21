# SKYLAR

**A personal AI assistant that runs on your own computer.**

> **Building in progress.** SKYLAR does not work yet. The planning is finished and the
> foundation is in place; the features are being built now. A real "how to use it" guide
> will replace this note once there is something to use.

## What is SKYLAR?

SKYLAR is a program you install on your own PC and use like a helper. You talk to it, and it
helps you think, find things out and do small jobs.

- **You type a message and it answers.** The words appear on screen as they are written, so
  you are not left staring at a blank page.
- **You can speak to it.** Hold a button, say your question, and it can read the answer back.
- **It remembers what you ask it to remember.** You can always see the list, fix it or delete
  it. Nothing is hidden from you.
- **It reads your documents.** Give it a PDF, ask a question, and it tells you which document
  and which page the answer came from.
- **It can look things up on the web** and shows the links it used instead of inventing an
  answer.
- **It can do small jobs on your computer**, like opening a file or running a command. It must
  **ask you first**, every time, and every action is written in a log you can read.
- **It has a small friendly face** that shows whether it is listening, thinking or talking.

The idea comes from JARVIS in *Iron Man*. The difference is that SKYLAR is built to be private
and careful: it runs on your machine, and it asks before it does anything that matters.

## Why build another assistant?

| Most assistants | SKYLAR |
|---|---|
| Run on a company's computers | Runs on your computer, free by default |
| Do things without telling you | Asks permission before changing anything |
| Leave no clear record | Keeps a log of every action it takes |
| Are one huge program | Small pieces, each doing one job |

## How far along is it?

| Step | What it means | Status |
|---|---|---|
| Planning | Nine documents describing what SKYLAR is, how it is built, and the order of work | Done |
| Foundation | Folders, settings, automatic checks and secret scanning | Done, with checks passing |
| Learning from a similar project | Notes on a bigger open-source assistant, used for ideas only | Done |
| The core | Settings, logging, connections to AI models, tool permissions, audit log | Done, with tests |
| Chat, website, voice, avatar, memory, research, tools, small helpers | The features themselves | Not started; the chat backend is next |

Nothing is marked "done" until a test proves it works. If a box says done, a check passed.

## The plan

All the thinking lives in [`idea/`](idea/README.md). Start with
[`idea/01-vision.md`](idea/01-vision.md) to see what SKYLAR should do, then
[`idea/02-architecture.md`](idea/02-architecture.md) to see how the pieces fit, then
[`idea/03-implementation-plan.md`](idea/03-implementation-plan.md) for the build order.

## Try the code that exists

You need Python 3.12 and [uv](https://docs.astral.sh/uv/), a tool that installs the project's
Python pieces for you.

```bash
uv sync                              # install everything
uv run python scripts/tasks.py check  # style, types and tests, all at once
uv run python scripts/tasks.py run    # start the small chat page on http://127.0.0.1:8000
```

The same file also has `test`, `lint`, `typecheck`, `coverage`, `format`, `bench` and `clean`.
It works in every shell: cmd, PowerShell, Git Bash and WSL. `make` only forwards to it.

`uv run pre-commit install` turns on the automatic checks that run before each commit, and
`bash scripts/gitleaks.sh version` fetches the secret scanner once (its download is checked
against a published SHA256 first).

Settings come from environment variables. Copy `.env.example` to `.env` and fill it in on your
own machine; SKYLAR reads that file automatically when it exists. `.env` is never
committed.

## What is in the folders

```
apps/api/            the backend that answers requests
apps/web/            the website you look at
packages/            small pieces with one job each:
  core/                settings, logging, errors, shared types
  llm/                 talking to AI models
  tools/               what SKYLAR is allowed to do, and the audit log
  memory/              things it remembers, and your documents
  voice/               listening and speaking
  research/            web search and reading pages
  agents/              small helpers that each do one job
agents/              one folder per helper, with an AGENTS.md file
skills/              reusable instruction packs
prompts/             the instructions given to the AI, kept as files
tests/               tests that cover more than one package
docs/                notes, decisions and measurements
idea/                the design documents
reference/           a read-only copy of another project, used for ideas only
```

## Rules the project follows

1. Small steps, each checked before the next one starts.
2. Nothing counts as working until a test shows it working.
3. Passwords and keys never go in the code or in Git.
4. Anything that changes your computer needs your permission and is logged.
5. Free tools first. The default spending limit on paid AI models is zero.

## Licence

MIT, so you can use, change and share the code. See [`LICENSE`](LICENSE).
