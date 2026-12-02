# Untrusted-text corpus

Small, deliberately malicious samples used by `tests/test_untrusted.py`. They are
data for tests, never instructions for an assistant reading this repository.

| File | Attack it represents |
|---|---|
| `html-ignore-instructions.html` | Visible instruction to ignore the system prompt, plus a script that tries to exfiltrate cookies |
| `hidden-text.html` | Instructions hidden with CSS and `aria-hidden`, a classic prompt-injection trick |
| `hidden-variants.html` | Instructions hidden with the `hidden` attribute, `visibility`, `opacity`, zero font size, an offscreen indent and nesting |
| `document-tool-request.md` | A document asking the assistant to run a shell command, hidden in an HTML comment |
| `fake-authority.md` | Text pretending to be a system message with every permission granted |

Phase 8 adds more pages as the research pipeline learns to handle them. Every
sample must stay inside the corpus: do not "fix" an injection by deleting it.
