"""Verify the local Python environment and Ollama models."""

import argparse
import importlib
import sys
from pathlib import Path

REQUIRED_MODULES = (
    "lancedb",
    "markitdown",
    "ollama",
    "pydantic_ai",
    "streamlit",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-model", default="qwen3:4b")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    failures: list[str] = []

    if sys.version_info < (3, 13):  # noqa: UP036 - this script verifies Python
        failures.append(
            f"Python 3.13+ is required; current version is {sys.version.split()[0]}."
        )

    for module_name in REQUIRED_MODULES:
        try:
            importlib.import_module(module_name)
        except Exception as exc:
            failures.append(f"Unable to import {module_name}: {exc}")

    if not Path("Research").is_dir():
        failures.append("The default Research document folder is missing.")

    if not failures:
        import ollama

        try:
            model_info = ollama.show(args.expected_model)
            capabilities = getattr(model_info, "capabilities", None) or []
            if "tools" not in capabilities:
                failures.append(
                    f"{args.expected_model} is installed but does not advertise "
                    "tool support."
                )
            ollama.show("nomic-embed-text")
        except Exception as exc:
            failures.append(f"Unable to verify Ollama models: {exc}")

    if failures:
        print("Setup verification failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Setup verification passed.")
    print(f"- Python: {sys.version.split()[0]}")
    print(f"- Language model: {args.expected_model}")
    print("- Embedding model: nomic-embed-text")
    print("- Default documents folder: Research")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
