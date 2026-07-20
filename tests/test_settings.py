from core.settings import AppSettings


def test_default_settings(monkeypatch):
    for name in (
        "RAG_DEFAULT_MODEL",
        "RAG_EMBEDDING_MODEL",
        "RAG_DEFAULT_FOLDER",
        "RAG_MAX_TOOL_CALLS",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = AppSettings.from_env()

    assert settings.default_model == "qwen3:4b"
    assert settings.embedding_model == "nomic-embed-text"
    assert settings.default_folder == "Research"
    assert settings.max_tool_calls == 4


def test_environment_overrides(monkeypatch):
    monkeypatch.setenv("RAG_DEFAULT_MODEL", "qwen3:8b")
    monkeypatch.setenv("RAG_EMBEDDING_MODEL", "custom-embed")
    monkeypatch.setenv("RAG_DEFAULT_FOLDER", "C:/Documents")
    monkeypatch.setenv("RAG_MAX_TOOL_CALLS", "6")

    settings = AppSettings.from_env()

    assert settings.default_model == "qwen3:8b"
    assert settings.embedding_model == "custom-embed"
    assert settings.default_folder == "C:/Documents"
    assert settings.max_tool_calls == 6


def test_invalid_tool_limit_uses_safe_default(monkeypatch):
    monkeypatch.setenv("RAG_MAX_TOOL_CALLS", "not-a-number")

    assert AppSettings.from_env().max_tool_calls == 4
