from unittest.mock import MagicMock, patch

from src import index_service


@patch("src.index_service.VectorStoreIndex")
@patch("src.index_service.ChromaStore")
@patch("src.index_service.save_manifest")
@patch("src.index_service.build_index")
@patch("src.index_service.load_manifest")
@patch("src.index_service.content_manifest")
@patch("src.index_service.validate_data_directory")
@patch("src.index_service.configure_models")
def test_build_or_load_index_builds_when_manifest_changes(
    configure_models,
    validate_data_directory,
    content_manifest,
    load_manifest,
    build_index,
    save_manifest,
    chroma_store,
    vector_store_index,
):
    markdown_file = MagicMock()
    validate_data_directory.return_value = [markdown_file]
    content_manifest.return_value = {"profile.md": "new"}
    load_manifest.return_value = {"profile.md": "old"}

    store = chroma_store.return_value
    vector_store_index.from_vector_store.return_value = "index"

    index, status = index_service.build_or_load_index()

    configure_models.assert_called_once_with()
    build_index.assert_called_once_with(store)
    save_manifest.assert_called_once()
    assert status == "Built the index from 1 Markdown file(s)."
    assert index == "index"


@patch("src.index_service.VectorStoreIndex")
@patch("src.index_service.ChromaStore")
@patch("src.index_service.save_manifest")
@patch("src.index_service.build_index")
@patch("src.index_service.load_manifest")
@patch("src.index_service.content_manifest")
@patch("src.index_service.validate_data_directory")
@patch("src.index_service.configure_models")
def test_build_or_load_index_loads_when_manifest_matches(
    configure_models,
    validate_data_directory,
    content_manifest,
    load_manifest,
    build_index,
    save_manifest,
    chroma_store,
    vector_store_index,
):
    validate_data_directory.return_value = [MagicMock()]
    manifest = {"profile.md": "same"}
    content_manifest.return_value = manifest
    load_manifest.return_value = manifest
    vector_store_index.from_vector_store.return_value = "index"

    index, status = index_service.build_or_load_index()

    build_index.assert_not_called()
    save_manifest.assert_not_called()
    assert status == "Loaded the persistent index from 1 Markdown file(s)."
    assert index == "index"
