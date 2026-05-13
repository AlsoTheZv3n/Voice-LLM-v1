"""Phase 3 Smoke - Qwen laden + eine einfache Konversation ohne Tools."""

from llm.model import QwenLLM


def main() -> None:
    llm = QwenLLM(tool_map={}, tools=[])
    print("\n=== Test 1: Begruessung ===")
    print(llm.run("Sag hallo auf Deutsch in einem Satz."))

    print("\n=== Test 2: Folgefrage (History) ===")
    print(llm.run("Welche Sprache spreche ich gerade?"))

    print("\n=== Test 3: Reset + neue Frage ===")
    llm.reset()
    print(llm.run("Wie viel ist zwei plus drei?"))


if __name__ == "__main__":
    main()
