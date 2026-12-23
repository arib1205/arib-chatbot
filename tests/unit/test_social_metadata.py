from pathlib import Path

import pytest

from scripts.inject_social_metadata import inject_social_metadata


def test_inject_social_metadata_replaces_streamlit_title(tmp_path: Path) -> None:
    index_path = tmp_path / "index.html"
    index_path.write_text(
        "<html><head><title>Streamlit</title></head></html>",
        encoding="utf-8",
    )

    inject_social_metadata(index_path)

    html = index_path.read_text(encoding="utf-8")
    assert "<title>Streamlit</title>" not in html
    assert "<title>Ask Arib</title>" in html
    assert 'property="og:title" content="Ask Arib"' in html
    assert "social-preview.png" in html


def test_inject_social_metadata_rejects_missing_title(tmp_path: Path) -> None:
    index_path = tmp_path / "index.html"
    index_path.write_text("<html><head></head></html>", encoding="utf-8")

    with pytest.raises(RuntimeError, match="Could not find"):
        inject_social_metadata(index_path)


def test_inject_social_metadata_is_idempotent(tmp_path: Path) -> None:
    index_path = tmp_path / "index.html"
    original = "<html><head><title>Streamlit</title></head></html>"
    index_path.write_text(original, encoding="utf-8")

    inject_social_metadata(index_path)
    injected = index_path.read_text(encoding="utf-8")
    inject_social_metadata(index_path)

    assert index_path.read_text(encoding="utf-8") == injected
