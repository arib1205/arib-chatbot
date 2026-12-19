from src.vector_store import ChromaStore


def test_chroma_store_persists_collection_in_temp_directory(tmp_path):
    store = ChromaStore(str(tmp_path))

    first_vector_store = store.get_vector_store()
    second_vector_store = store.get_vector_store()

    assert first_vector_store is not None
    assert second_vector_store is not None
    assert store.client.get_collection("personal_bio").count() == 0


def test_chroma_store_rebuild_recreates_empty_collection(tmp_path):
    store = ChromaStore(str(tmp_path))
    store.get_vector_store()

    rebuilt_vector_store = store.rebuild_collection()

    assert rebuilt_vector_store is not None
    assert store.client.get_collection("personal_bio").count() == 0
