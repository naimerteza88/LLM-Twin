"""Runtime settings for the local RAG application."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _positive_int(name: str, default: int) -> int:
    """Read a positive integer environment variable with a safe fallback."""
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    try:
        value = int(raw_value)
    except ValueError:
        return default

    return value if value > 0 else default


@dataclass(frozen=True)
class AppSettings:
    """Configuration that can be overridden without editing source code."""

    default_model: str
    embedding_model: str
    default_folder: str
    max_tool_calls: int

    @classmethod
    def from_env(cls) -> AppSettings:
        """Build application settings from environment variables."""
        return cls(
            # A 4B model is the safest first-run choice for a 16 GB Intel PC.
            default_model=os.getenv("RAG_DEFAULT_MODEL", "qwen3:4b"),
            embedding_model=os.getenv("RAG_EMBEDDING_MODEL", "nomic-embed-text"),
            default_folder=os.getenv("RAG_DEFAULT_FOLDER", "Research"),
            max_tool_calls=_positive_int("RAG_MAX_TOOL_CALLS", 4),
        )
