from unittest.mock import MagicMock, patch

from src.vector_store import ChromaStore


@patch("src.vector_store.ChromaVectorStore")
@patch("src.vector_store.chromadb.PersistentClient")
def test_get_vector_store_uses_personal_bio_collection(
    persistent_client,
    chroma_vector_store,
):
    collection = MagicMock()
    persistent_client.return_value.get_or_create_collection.return_value = collection

    store = ChromaStore("/tmp/chroma-test")

    result = store.get_vector_store()

    persistent_client.assert_called_once_with(path="/tmp/chroma-test")
    persistent_client.return_value.get_or_create_collection.assert_called_once_with(
        "personal_bio"
    )
    chroma_vector_store.assert_called_once_with(chroma_collection=collection)
    assert result == chroma_vector_store.return_value


@patch("src.vector_store.ChromaVectorStore")
@patch("src.vector_store.chromadb.PersistentClient")
def test_rebuild_collection_replaces_existing_collection(
    persistent_client,
    chroma_vector_store,
):
    collection = MagicMock()
    client = persistent_client.return_value
    client.get_or_create_collection.return_value = collection

    store = ChromaStore("/tmp/chroma-test")
    result = store.rebuild_collection()

    client.delete_collection.assert_called_once_with("personal_bio")
    client.get_or_create_collection.assert_called_once_with("personal_bio")
    chroma_vector_store.assert_called_once_with(chroma_collection=collection)
    assert result == chroma_vector_store.return_value
