# Local LLM with Agentic RAG — Intel/16 GB Edition

A Windows-focused learning project for asking questions about local documents
with Ollama, Pydantic AI, LanceDB, MarkItDown, and Streamlit.

This derivative is configured for a PC with **16 GB RAM and Intel UHD Graphics
770**. It uses `qwen3:4b` as the safe first-run model and supports upgrading to
`qwen3:8b` when better tool-calling reliability is more important than speed.

> [!IMPORTANT]
> Intel UHD 770 uses shared system memory and does not provide NVIDIA CUDA.
> Current Ollama versions may accelerate it through Vulkan, but CPU or mixed
> CPU/GPU processing is normal. The 4B profile validates the setup; the 8B
> profile generally provides better agentic RAG quality.

## What the application does

1. Converts supported documents into text with MarkItDown.
2. Splits the text into overlapping chunks.
3. Creates local embeddings with `nomic-embed-text` through Ollama.
4. Stores vectors in a local LanceDB database under `storage/`.
5. Lets the language model decide when to search the document database.
6. Streams an answer in Streamlit with source references.

```mermaid
flowchart TD
    A["Local documents"] --> B["MarkItDown"]
    B --> C["Ollama embeddings"]
    C --> D["LanceDB"]
    E["Question"] --> F["Pydantic AI agent"]
    F --> D
    D --> F
    F --> G["Streamlit answer"]
```

Supported inputs include PDF, DOCX, PPTX, XLSX, Markdown, HTML, CSV, and JSON.

## Hardware profiles

| Profile | Model | Approximate model download | Trade-off |
| --- | --- | ---: | --- |
| `light` | `qwen3:4b` | 2.5 GB | Safer first run; may occasionally miss a document search |
| `quality` | `qwen3:8b` | 5.2 GB | Better tool calling; slower and uses more memory |

The upstream default `qwen3.5:9b` is about 6.6 GB before runtime overhead. It is
not the default here because Windows, the vector database, context cache, and
the model must share 16 GB of system RAM.

## Requirements

- Windows 11 recommended
- Git
- [Ollama for Windows](https://ollama.com/download/windows)
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- At least 12 GB free disk space for dependencies, one language model, and caches

Install Git and `uv` from PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
```

Install Ollama from its official Windows installer, start it once, and verify:

```powershell
ollama --version
curl.exe http://localhost:11434/api/version
```

## Quick start on Windows

Open PowerShell in the repository folder. If script execution is restricted,
allow it for the current PowerShell process only:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

Run the light setup:

```powershell
.\scripts\setup_windows.ps1 -Profile light
```

The script installs Python 3.13 through `uv`, synchronizes dependencies, pulls
the embedding and language models, and verifies the installation.

For the higher-quality 8B model:

```powershell
.\scripts\setup_windows.ps1 -Profile quality
```

Start the application:

```powershell
.\scripts\run_windows.ps1
```

Or start it directly:

```powershell
uv run streamlit run interfaces/streamlit_app.py
```

Open <http://localhost:8501> if the browser does not open automatically.

## Using your documents safely

The included `Research/project_phoenix.md` file provides a small, completely
synthetic demonstration document. For personal use, place confidential or
institution-owned material **outside this Git repository** and enter its
absolute path in the Streamlit sidebar.

Example:

```text
C:\Users\YOUR_NAME\Documents\RAG-Private
```

Do not commit student data, employee information, Jira exports, credentials,
internal URLs, unpublished policy documents, or other restricted material.
The project ignores `private-docs/`, `Research/private/`, and `data-private/`,
but an external folder is safer.

After adding or changing files, select **Re-index Documents** in the sidebar.

## Configuration

The Windows run script accepts overrides:

```powershell
.\scripts\run_windows.ps1 `
    -Model qwen3:8b `
    -DocumentsFolder "C:\Users\YOUR_NAME\Documents\RAG-Private" `
    -MaxToolCalls 4
```

The application also reads these environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `RAG_DEFAULT_MODEL` | `qwen3:4b` | Initially selected Ollama model |
| `RAG_EMBEDDING_MODEL` | `nomic-embed-text` | Embedding model |
| `RAG_DEFAULT_FOLDER` | `Research` | Initial document directory |
| `RAG_MAX_TOOL_CALLS` | `4` | Search-call limit per question |

The app disables Qwen thinking mode for responsive local inference and limits
search calls to avoid runaway loops.

## Verify and test

Verify a completed light installation:

```powershell
uv run python scripts/verify_setup.py --expected-model qwen3:4b
```

Run automated tests and linting:

```powershell
uv run pytest
uv run ruff check .
```

GitHub Actions repeats these checks on pushes and pull requests without needing
an Ollama server or a downloaded model.

For a quick local benchmark without a cloud judge:

```powershell
uv run python -m bench --models qwen3:4b qwen3:8b --limit 3 --no-judge
```

Benchmarking runs real model inference and can be slow on this hardware. Results
are written under the ignored `bench/results/` directory.

## Performance checks

While an answer is generating, open another PowerShell window:

```powershell
ollama ps
```

This indicates whether the loaded model is using CPU, GPU, or a mixture. You can
also inspect **Task Manager → Performance → GPU** and select a Compute or Vulkan
graph. Shared GPU memory is taken from the same 16 GB system RAM.

If Vulkan is unstable, force CPU inference and restart Ollama:

```powershell
setx OLLAMA_VULKAN 0
```

To remove that user-level override later:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_VULKAN", $null, "User")
```

## Troubleshooting

### No model appears in the sidebar

```powershell
ollama pull qwen3:4b
ollama list
```

Then select **Refresh Models**. The app deliberately lists only models that
advertise tool-calling support.

### Ollama connection error

Start Ollama from the Windows Start menu and verify:

```powershell
curl.exe http://localhost:11434/api/version
```

### High memory use or an unresponsive PC

- Use `qwen3:4b`.
- Close browsers, Docker Desktop, virtual machines, and games.
- Use **New Chat** periodically so conversation history stays short.
- Keep Ollama's default context size for the first run.
- Unload a model after use with `ollama stop qwen3:4b`.

### The model answers without searching documents

This is a known small-model trade-off. Retry with a focused question or move to
the quality profile:

```powershell
ollama pull qwen3:8b
.\scripts\run_windows.ps1 -Model qwen3:8b
```

### Documents changed but answers did not

Select **Re-index Documents**. The local vector store is intentionally excluded
from Git through `.gitignore`.

## Repository hygiene

Before every commit:

```powershell
git status --short
git diff --cached
```

Commit source code, tests, lockfiles, safe documentation, and synthetic sample
data. Never commit `.venv/`, `storage/`, `.env`, local model weights, private
documents, API keys, or production exports.

Use [`LEARNING_NOTES.md`](LEARNING_NOTES.md) to record honest experiments and
limitations. See [`ATTRIBUTION.md`](ATTRIBUTION.md) for upstream credit.

## Project structure

```text
core/                       RAG agent, document loader, models, settings
interfaces/streamlit_app.py Streamlit user interface
scripts/setup_windows.ps1   Hardware-profile setup automation
scripts/run_windows.ps1     Configurable Windows launcher
scripts/verify_setup.py      Local environment verification
tests/                      Automated tests
Research/                   Synthetic demonstration document
storage/                    Generated local vector database; ignored by Git
```

## Attribution and license

This project is derived from
[`amscotti/local-LLM-with-RAG`](https://github.com/amscotti/local-LLM-with-RAG)
by Anthony Scotti. The original copyright notice is retained.

The software is distributed under the [MIT License](LICENSE). The bundled model
files are downloaded separately through Ollama and may have their own licenses.
No model weights are stored in this repository.
