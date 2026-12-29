"""Tests for the chat-app lesson: GPT, Claude and Grok through Foundry, with fake clients."""

from types import SimpleNamespace
from unittest.mock import MagicMock

from ai103.chat_app import (
    ask_claude,
    ask_responses_api,
    instructions_without_tools,
    summarize_claude,
    summarize_responses_api,
)

QUESTION = "Que panel de Longi es el mejor para granjas solares, no importa el precio."


def test_instructions_without_tools_keeps_the_topics_and_drops_the_tools():
    instructions = instructions_without_tools()

    assert instructions.startswith("# System instructions.")
    assert "PV module quality" in instructions
    assert "## Tools." not in instructions
    assert "Foundry IQ" not in instructions


def test_gpt_and_grok_send_a_responses_api_request_and_summarize_the_same_way():
    client = MagicMock()
    client.responses.create.return_value = SimpleNamespace(
        id="resp_123",
        usage=SimpleNamespace(total_tokens=850),
        status="completed",
        output_text="LONGi Hi-MO 9",
    )

    response = ask_responses_api(client, "grok-4.3", instructions_without_tools(), QUESTION)

    client.responses.create.assert_called_once_with(
        model="grok-4.3", instructions=instructions_without_tools(), input=QUESTION
    )
    assert summarize_responses_api(response) == {
        "id": "resp_123",
        "tokens": 850,
        "status": "completed",
        "text": "LONGi Hi-MO 9",
    }


def test_claude_sends_a_messages_request_with_max_tokens():
    client = MagicMock()

    ask_claude(client, "claude-haiku-5-5", instructions_without_tools(), QUESTION)

    sent = client.messages.create.call_args.kwargs
    assert sent["model"] == "claude-haiku-5-5"
    assert sent["max_tokens"] == 16000
    assert sent["system"] == instructions_without_tools()
    assert sent["messages"] == [{"role": "user", "content": QUESTION}]


def test_claude_summary_adds_tokens_uses_stop_reason_and_keeps_only_text():
    response = SimpleNamespace(
        id="msg_456",
        usage=SimpleNamespace(input_tokens=120, output_tokens=730),
        stop_reason="end_turn",
        content=[
            SimpleNamespace(type="thinking", thinking="..."),
            SimpleNamespace(type="text", text="LONGi "),
            SimpleNamespace(type="text", text="Hi-MO 9"),
        ],
    )

    assert summarize_claude(response) == {
        "id": "msg_456",
        "tokens": 850,
        "status": "end_turn",
        "text": "LONGi Hi-MO 9",
    }
