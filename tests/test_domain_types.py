"""Phase 3.4: the domain models validate their shape and serialize cleanly."""

import pytest
from pydantic import ValidationError

from core.types import Conversation, Message, Task, ToolCall, ToolResult


def test_message_defaults_and_json() -> None:
    message = Message(role="user", content="hello")

    assert message.conversation_id == "default"
    assert message.created_at.tzinfo is not None
    assert message.model_dump(mode="json")["role"] == "user"


def test_message_rejects_an_unknown_role() -> None:
    with pytest.raises(ValidationError):
        Message(role="robot", content="hello")  # type: ignore[arg-type]


def test_message_is_immutable() -> None:
    message = Message(role="user", content="hello")

    with pytest.raises(ValidationError):
        message.content = "changed"  # type: ignore[misc]


def test_conversation_groups_messages() -> None:
    messages = (Message(role="user", content="hi"), Message(role="assistant", content="hello"))

    conversation = Conversation(title="first", messages=messages)

    assert len(conversation.id) == 32
    assert conversation.messages[1].content == "hello"


def test_tool_call_and_result_round_trip() -> None:
    call = ToolCall(tool="read_file", arguments={"path": "notes.txt"})
    result = ToolResult(call_id=call.id, ok=True, output="contents")

    assert result.call_id == call.id
    assert call.arguments["path"] == "notes.txt"


def test_task_defaults_to_pending_and_rejects_bad_status() -> None:
    task = Task(title="summarise the notes")
    assert task.status == "pending"
    assert task.created_by == "user"

    with pytest.raises(ValidationError):
        Task(title="x", status="almost")  # type: ignore[arg-type]
