from agent import agent
from config import Settings

settings = Settings()

def main():
    print("Research Agent (type 'exit' to quit)")
    print("-" * 40)

    config = {"configurable": {"thread_id": "research-session"}, "recursion_limit": settings.max_iterations,}

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        for chunk in agent.stream(
            {"messages": [("user", user_input)]},
            config=config,
        ):
            if "model" not in chunk:
                continue

            messages = chunk["model"].get("messages", [])

            for msg in messages:

                # 1️⃣ Print tool calls
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    for call in msg.tool_calls:
                        name = call["name"]
                        args = call["args"]

                        # hide large content
                        if "content" in args:
                            print(f"\n→ {name}(...)")
                            print(f'Final answer: {args["content"]}')
                        else:
                            print(f"\n→ {name}({args})")

                # 2️⃣ Print reasoning / final answer
                if getattr(msg, "content", None):
                    print(f"\nAgent: {msg.content}")

if __name__ == "__main__":
    main()