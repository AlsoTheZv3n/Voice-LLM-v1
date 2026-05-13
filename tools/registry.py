"""Tool Registry (JSON Schema fuer Qwen).

Phase 4.1: TOOLS-Liste im Qwen-Tool-Format.
Wird an `tokenizer.apply_chat_template(..., tools=TOOLS)` uebergeben.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_system_info",
            "description": "Gibt System-Informationen zurueck: CPU, RAM, Disk, Prozesse.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": ["cpu", "ram", "disk", "processes", "all"],
                    }
                },
                "required": ["category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell",
            "description": (
                "Fuehrt diagnostische Shell-Befehle aus (PowerShell auf Windows, bash auf Linux). "
                "Nur sichere, read-only Befehle aus einer Whitelist."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "timeout": {"type": "integer", "default": 10},
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "network_diagnose",
            "description": "Netzwerk-Diagnose: ping, DNS-Lookup oder Port-Check.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["ping", "dns", "port_check"],
                    },
                    "target": {"type": "string"},
                    "port": {"type": "integer"},
                },
                "required": ["action", "target"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "manage_service",
            "description": "Dienst starten, stoppen, neustarten oder Status abfragen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {"type": "string"},
                    "action": {
                        "type": "string",
                        "enum": ["start", "stop", "restart", "status"],
                    },
                },
                "required": ["service_name", "action"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Durchsucht die interne IT-Dokumentation und Runbooks (semantische Suche).",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                },
                "required": ["query"],
            },
        },
    },
]
