"""Qwen2.5 Tool-Call Parser.

Phase 3.2:
- parse_tool_call(text) -> Optional[ToolCall]
- clean_response(text) -> str (entfernt <|im_end|>, <tool_call>, <tool_response>)
"""

import json
import re
from dataclasses import dataclass


@dataclass
class ToolCall:
    name: str
    arguments: dict


_TOOL_CALL_RE = re.compile(r"<tool_call>(.*?)</tool_call>", re.DOTALL)
_TOOL_RESPONSE_RE = re.compile(r"<tool_response>.*?</tool_response>", re.DOTALL)
_IM_END_RE = re.compile(r"<\|im_end\|>")


def parse_tool_call(text: str) -> ToolCall | None:
    """Qwen2.5 Format: <tool_call>{"name": "...", "arguments": {...}}</tool_call>

    Gibt None zurueck wenn kein Tool-Call enthalten ist oder JSON malformed ist.
    """
    if not text:
        return None
    match = _TOOL_CALL_RE.search(text)
    if not match:
        return None
    try:
        data = json.loads(match.group(1).strip())
    except (json.JSONDecodeError, TypeError):
        return None
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name:
        return None
    arguments = data.get("arguments", {})
    if not isinstance(arguments, dict):
        arguments = {}
    return ToolCall(name=name, arguments=arguments)


def clean_response(text: str) -> str:
    """Entfernt Qwen-spezielle Tokens aus der finalen Antwort."""
    if not text:
        return ""
    text = _IM_END_RE.sub("", text)
    text = _TOOL_CALL_RE.sub("", text)
    text = _TOOL_RESPONSE_RE.sub("", text)
    return text.strip()
