import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore

from src.config import CHROMA_DIR, COLLECTION_NAME


class ChromaStore:
    def __init__(self, path: str = str(CHROMA_DIR)) -> None:
        self.client = chromadb.PersistentClient(path=path)

    def get_vector_store(self) -> ChromaVectorStore:
        collection = self.client.get_or_create_collection(COLLECTION_NAME)
        return ChromaVectorStore(chroma_collection=collection)

    def rebuild_collection(self) -> ChromaVectorStore:
        try:
            self.client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

        collection = self.client.get_or_create_collection(COLLECTION_NAME)
        return ChromaVectorStore(chroma_collection=collection)
