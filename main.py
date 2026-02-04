"""Main application entry point."""

from __future__ import annotations

import argparse
import sys

from agents.os_agent import create_agent
from utils.logger import get_logger

logger = get_logger("main")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="OS Automation Agent")
    parser.add_argument("--provider", default=None, help="LLM provider (openai/anthropic/ollama)")
    parser.add_argument("--model", default=None, help="Optional model override")
    parser.add_argument("--message", default=None, help="Single message to process")
    parser.add_argument("--web-mode", action="store_true", help="Enable web bridge mode")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()

    try:
        agent = create_agent(provider=args.provider, model=args.model)
    except Exception as exc:
        logger.exception("Failed to initialize agent: %s", exc)
        print("❌ Failed to initialize agent. Check your .env and dependencies.")
        return 1

    if args.web_mode:
        if not args.message:
            print("No message provided.")
            return 1
        response = agent.run(args.message)
        print(response)
        return 0

    # Interactive mode
    print("=" * 60)
    print("🤖 OS Automation Agent - Secure Automation")
    print("=" * 60)
    print("Type 'exit' or 'quit' to end session.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except KeyboardInterrupt:
            print("\n👋 Session interrupted. Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "q"}:
            print("👋 Goodbye!")
            break

        print("🤖 Agent: ", end="")
        try:
            response = agent.run(user_input)
        except Exception as exc:
            logger.exception("Agent error: %s", exc)
            response = f"Error: {exc}"
        print(response)
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
