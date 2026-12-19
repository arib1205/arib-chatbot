from unittest.mock import MagicMock, patch

import pytest

from src.index_builder import validate_data_directory


def test_validate_data_directory_raises_when_empty(tmp_path):
    with pytest.raises(ValueError, match="No Markdown files found"):
        validate_data_directory(tmp_path)


@patch("src.index_builder.VectorStoreIndex")
@patch("src.index_builder.SimpleDirectoryReader")
@patch("src.index_builder.StorageContext")
def test_build_index_loads_documents_and_reports_count(
    storage_context,
    simple_reader,
    vector_store_index,
    tmp_path,
):
    (tmp_path / "profile.md").write_text("# Profile", encoding="utf-8")
    store = MagicMock()
    vector_store = MagicMock()
    store.rebuild_collection.return_value = vector_store
    storage_context.from_defaults.return_value = "storage"
    simple_reader.return_value.load_data.return_value = ["document"]

    from src.index_builder import build_index

    count = build_index(store, tmp_path)

    store.rebuild_collection.assert_called_once_with()
    storage_context.from_defaults.assert_called_once_with(vector_store=vector_store)
    vector_store_index.from_documents.assert_called_once_with(
        ["document"],
        storage_context="storage",
        show_progress=True,
    )
    assert count == 1
