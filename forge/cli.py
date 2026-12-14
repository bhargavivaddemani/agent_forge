"""Command line: python -m forge samples/expense_approval.txt --out generated"""
import argparse
import sys
from pathlib import Path

from .extractor import ExtractionError, extract
from .pipeline import build


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="forge", description="Turn workflow notes into a starter LangGraph agent."
    )
    parser.add_argument("notes", type=Path, help="text file with the expert's notes")
    parser.add_argument("--out", type=Path, default=Path("generated"), help="output folder")
    parser.add_argument("--llm", choices=["anthropic", "gemini"], help="use an LLM extractor (experimental)")
    args = parser.parse_args(argv)

    text = args.notes.read_text(encoding="utf-8")
    try:
        extractor = extract
        if args.llm:
            from .llm_extractor import anthropic_extractor, extract_with_llm

            if args.llm == "gemini":
                from .gemini import gemini_complete

                complete = gemini_complete()
                extractor = lambda text: extract_with_llm(text, complete)  # noqa: E731
            else:
                extractor = anthropic_extractor()
        paths = build(text, args.out, extractor)
    except (ExtractionError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for label, path in paths.items():
        print(f"{label}: {path}")
    return 0
