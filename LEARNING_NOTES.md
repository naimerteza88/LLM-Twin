# Learning Notes

Use this file to record experiments without overstating results. Add dates,
hardware details, model names, document counts, observed limitations, and the
exact commands used.

## Experiment template

### YYYY-MM-DD — Short title

- **Goal:**
- **Hardware:** 16 GB RAM, Intel UHD Graphics 770
- **Model:**
- **Document set:** Synthetic or publicly redistributable files only
- **Commands:**
- **Result:**
- **Observed limitations:**
- **Next step:**

## Planned experiments

- Compare `qwen3:4b` and `qwen3:8b` on identical document questions.
- Record whether Ollama reports CPU, GPU, or mixed processing via `ollama ps`.
- Measure first-response latency and qualitative citation accuracy.
- Test PDF, DOCX, XLSX, CSV, and Markdown ingestion with non-sensitive samples.
- Confirm that ignored private-document folders never appear in `git status`.
