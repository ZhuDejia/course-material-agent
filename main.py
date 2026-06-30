import argparse
from pathlib import Path

from agent import build_agent, run_agent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Course Material Agent for local PDF/PPTX study support."
    )
    parser.add_argument(
        "--file",
        "--pdf",
        dest="file_path",
        required=True,
        help="Path to a local PDF or PPTX file.",
    )
    parser.add_argument("--question", help="Ask a single question and exit.")
    return parser.parse_args()


def build_user_prompt(file_path: Path, question: str | None) -> str:
    if question:
        return (
            f"The local course file is at: {file_path}\n"
            f"Question: {question}\n"
            "Use the appropriate tools before answering."
        )
    return (
        f"The local course file is at: {file_path}\n"
        "Please inspect the file, identify the main topics, and provide a concise study summary. "
        "Use the appropriate tools before answering."
    )


def ask_loop(agent, file_path: Path) -> None:
    print("Agent ready. Ask about the file, or type exit to quit.")
    while True:
        question = input("\nYour question: ").strip()
        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            break
        prompt = build_user_prompt(file_path, question)
        answer = run_agent(agent, prompt)
        print("\nAnswer:")
        print(answer)


def main() -> None:
    args = parse_args()
    file_path = Path(args.file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    print("Building the agent. First tool call may take a few seconds...")
    agent = build_agent()

    if args.question:
        prompt = build_user_prompt(file_path, args.question)
        print(run_agent(agent, prompt))
        return

    initial_prompt = build_user_prompt(file_path, None)
    print("\nInitial summary:")
    print(run_agent(agent, initial_prompt))
    ask_loop(agent, file_path)


if __name__ == "__main__":
    main()
