from streamlit.testing.v1 import AppTest

from core import models


def test_app_handles_unavailable_ollama_without_crashing(monkeypatch):
    def unavailable():
        raise models.OllamaConnectionError("Start Ollama and refresh the model list.")

    monkeypatch.setattr(models, "get_list_of_models", unavailable)
    app = AppTest.from_file("interfaces/streamlit_app.py").run(timeout=20)

    assert len(app.exception) == 0
    assert any("Start Ollama" in error.value for error in app.error)
