from types import SimpleNamespace

import pytest

from core import models


def test_get_list_of_models_returns_only_tool_models(monkeypatch):
    installed = [
        SimpleNamespace(model="embedding-model"),
        SimpleNamespace(model="qwen3:8b"),
        SimpleNamespace(model="qwen3:4b"),
    ]
    capabilities = {
        "embedding-model": ["embedding"],
        "qwen3:8b": ["tools", "thinking"],
        "qwen3:4b": ["tools"],
    }

    monkeypatch.setattr(models.ollama, "list", lambda: {"models": installed})
    monkeypatch.setattr(
        models.ollama,
        "show",
        lambda name: SimpleNamespace(capabilities=capabilities[name]),
    )

    assert models.get_list_of_models() == ["qwen3:4b", "qwen3:8b"]


def test_get_list_of_models_reports_connection_error(monkeypatch):
    def fail():
        raise ConnectionError("service unavailable")

    monkeypatch.setattr(models.ollama, "list", fail)

    with pytest.raises(models.OllamaConnectionError, match="Start Ollama"):
        models.get_list_of_models()
