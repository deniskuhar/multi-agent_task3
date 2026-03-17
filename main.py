from __future__ import annotations

from agent import agent, new_session_config
from config import APP_TITLE, SEPARATOR


def _print_header() -> None:
    print(APP_TITLE)
    print("Type your question and press Enter.")
    print("Commands: 'exit' / 'quit' to leave,")
    print("          'new' to start a fresh conversation.")
    print()
    print(SEPARATOR)


def main() -> None:
    session_config = new_session_config()
    _print_header()

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        lowered = user_input.lower()
        if lowered in {"exit", "quit"}:
            print("Goodbye!")
            break

        if lowered == "new":
            session_config = new_session_config()
            print("\nStarted a fresh conversation.")
            print(SEPARATOR)
            continue

        try:
            result = agent.invoke(
                {"messages": [("user", user_input)]},
                config=session_config,
            )
        except Exception as exc:
            print(f"\nAgent error: {exc}")
            continue

        messages = result.get("messages", [])
        if messages:
            final_message = messages[-1]
            content = getattr(final_message, "content", "")
            if isinstance(content, list):
                content = "\n".join(
                    block.get("text", str(block)) if isinstance(block, dict) else str(block)
                    for block in content
                )
            print(f"\n{content}")


if __name__ == "__main__":
    main()
