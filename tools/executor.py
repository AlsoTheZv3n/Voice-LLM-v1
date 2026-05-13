"""Zentraler Tool-Dispatcher.

Phase 4.6: TOOL_MAP + execute_tool(name, arguments) -> dict.
Faengt unbekannte Tools, TypeError (falsche Args) und generelle Exceptions ab.
"""

from collections.abc import Callable

from tools.network import network_diagnose
from tools.rag import search_knowledge_base
from tools.services import manage_service
from tools.shell import run_shell
from tools.system_info import get_system_info

TOOL_MAP: dict[str, Callable[..., dict]] = {
    "get_system_info": get_system_info,
    "run_shell": run_shell,
    "network_diagnose": network_diagnose,
    "manage_service": manage_service,
    "search_knowledge_base": search_knowledge_base,
}


def execute_tool(name: str, arguments: dict) -> dict:
    fn = TOOL_MAP.get(name)
    if fn is None:
        return {"error": f"Tool '{name}' nicht gefunden"}
    try:
        return fn(**arguments)
    except TypeError as e:
        return {"error": f"Ungueltige Argumente fuer '{name}': {e}"}
    except Exception as e:
        return {"error": f"Tool-Fehler: {e}"}
