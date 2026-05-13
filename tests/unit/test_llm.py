"""LLM Parser Unit Tests (Phase 3.4).

Schnell - keine Modell-Last. Inferenz-Tests laufen separat als slow/integration.
"""

from llm.tool_parser import ToolCall, clean_response, parse_tool_call


def test_parse_valid_tool_call() -> None:
    text = '<tool_call>{"name": "get_system_info", "arguments": {"category": "cpu"}}</tool_call>'
    result = parse_tool_call(text)
    assert result is not None
    assert result.name == "get_system_info"
    assert result.arguments == {"category": "cpu"}


def test_parse_no_tool_call() -> None:
    assert parse_tool_call("Der CPU ist normal ausgelastet.") is None


def test_parse_malformed_json_returns_none() -> None:
    assert parse_tool_call("<tool_call>{invalid json}</tool_call>") is None


def test_parse_empty_input_returns_none() -> None:
    assert parse_tool_call("") is None
    assert parse_tool_call(None) is None  # type: ignore[arg-type]


def test_parse_missing_name_returns_none() -> None:
    text = '<tool_call>{"arguments": {"category": "cpu"}}</tool_call>'
    assert parse_tool_call(text) is None


def test_parse_returns_tool_call_dataclass() -> None:
    text = '<tool_call>{"name": "ping", "arguments": {}}</tool_call>'
    result = parse_tool_call(text)
    assert isinstance(result, ToolCall)


def test_clean_response_removes_im_end() -> None:
    out = clean_response("Ich schaue nach.<|im_end|>")
    assert "<|im_end|>" not in out
    assert out == "Ich schaue nach."


def test_clean_response_removes_tool_call_blocks() -> None:
    text = 'Vorher <tool_call>{"name":"x","arguments":{}}</tool_call> nachher'
    out = clean_response(text)
    assert "<tool_call>" not in out
    assert "Vorher" in out and "nachher" in out


def test_clean_response_removes_tool_response_blocks() -> None:
    text = 'Hier <tool_response>{"ok":true}</tool_response> Rest'
    out = clean_response(text)
    assert "<tool_response>" not in out


def test_clean_response_empty() -> None:
    assert clean_response("") == ""
