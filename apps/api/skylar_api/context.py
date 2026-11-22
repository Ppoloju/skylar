"""Keep the prompt small: a sliding window, plus a summary of what fell out.

Sending every message forever would eventually cost more time than the answer
itself, especially on a CPU-only model. Two limits apply:

1. At most `window` recent messages are sent.
2. When older messages leave the window, they are summarised once and the summary
   is stored on the conversation. The next turn reuses it instead of re-reading
   the whole history.

Summarising is a model call, so it must never break a chat: if it fails, the
window still shrinks and a warning is logged. `max_chars` is a second, crude cap
so one enormous pasted message cannot blow up the prompt.
"""

from __future__ import annotations

import logging

from core.types import Message
from llm import LLMProvider, Router
from skylar_api.db import Database

__all__ = ["build_context"]

log = logging.getLogger("skylar.context")

SUMMARY_PROMPT = (
    "You compress conversations for an assistant that must stay within a small "
    "context window. Keep names, decisions, open questions and facts the user "
    "asked you to remember. Drop small talk. Write at most 150 words, plain text."
)


async def build_context(
    db: Database,
    provider: LLMProvider | Router,
    conversation_id: str,
    *,
    prompt: str,
    window: int = 20,
    max_chars: int = 24_000,
) -> list[Message]:
    """The messages to send to the model: system prompt, summary, recent turns."""
    conversation = await db.get_or_create_conversation(conversation_id)
    recent = await db.messages_after(
        conversation_id, after_id=conversation.summary_through_id, limit=window * 4
    )

    summary = conversation.summary
    if len(recent) > window:
        older, recent = recent[:-window], recent[-window:]
        fresh = await _summarise(provider, summary, older)
        if fresh:
            summary = fresh
            await db.set_summary(conversation_id, summary, older[-1].id or 0)

    messages = [Message(role="system", content=prompt, conversation_id=conversation_id)]
    if summary:
        messages.append(
            Message(
                role="system",
                content=f"Summary of the earlier conversation:\n{summary}",
                conversation_id=conversation_id,
            )
        )
    messages.extend(recent)
    return _trim_by_chars(messages, max_chars)


async def _summarise(
    provider: LLMProvider | Router,
    existing: str,
    older: list[Message],
    *,
    per_message: int = 1200,
) -> str:
    """Fold the messages that left the window into the stored summary."""
    lines = [f"{message.role}: {message.content[:per_message]}" for message in older]
    body = "\n".join(lines)
    if existing:
        body = f"Summary so far:\n{existing}\n\nNew messages:\n{body}"
    request = [
        Message(role="system", content=SUMMARY_PROMPT),
        Message(role="user", content=body[:12_000]),
    ]
    try:
        completion = await provider.complete(request, temperature=0.2, max_tokens=300)
    except Exception:  # a summary is an optimisation; the chat must still answer
        log.warning("could not summarise the older messages", exc_info=True)
        return ""
    return completion.text.strip()


def _trim_by_chars(messages: list[Message], limit: int) -> list[Message]:
    """Drop the oldest turns until the prompt fits, never dropping the newest."""
    if sum(len(message.content) for message in messages) <= limit:
        return messages

    head = [message for message in messages if message.role == "system"]
    rest = [message for message in messages if message.role != "system"]
    used = sum(len(message.content) for message in head)
    kept: list[Message] = []
    for message in reversed(rest):
        if kept and used + len(message.content) > limit:
            break
        kept.append(message)
        used += len(message.content)
    return head + list(reversed(kept))
