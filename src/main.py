from __future__ import annotations

import argparse

from src.agent.run_manager import build_run_manager


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Customer Support Bot")
    parser.parse_args()  # DEBUG is controlled via env

    rm = build_run_manager(products_path="data/products.json")

    print("Smart Customer Support Bot (type 'exit' to quit)")
    while True:
        try:
            user_text = input("> ").strip()
        except EOFError:
            break

        if user_text.lower() in {"exit", "quit"}:
            break
        if not user_text:
            continue

        out = rm.run_turn(user_text)
        print(out.text)


if __name__ == "__main__":
    main()
