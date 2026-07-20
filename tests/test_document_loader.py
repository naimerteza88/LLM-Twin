from core.document_loader import split_text


def test_split_text_returns_empty_for_whitespace():
    assert split_text("   ") == []


def test_split_text_preserves_overlap():
    text = "abcdefghij"

    chunks = split_text(text, chunk_size=6, overlap=2)

    assert chunks == ["abcdef", "efghij", "ij"]
