import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore

from src.config import CHROMA_DIR, COLLECTION_NAME


class ChromaStore:
    """Manage access to the persistent Chroma collection used for profile vectors.

    Attributes:
        client: Persistent Chroma client for the configured database directory.
    """
    def __init__(self, path: str = str(CHROMA_DIR)) -> None:
        """Initialize a persistent Chroma client.

        Args:
            path: Filesystem directory used by Chroma to store database files.

        Returns:
            None.
        """
        self.client = chromadb.PersistentClient(path=path)

    def get_vector_store(self) -> ChromaVectorStore:
        """Return the LlamaIndex vector store for the configured collection.

        Args:
            None.

        Returns:
            A `ChromaVectorStore` connected to the `personal_bio` collection.
        """
        collection = self.client.get_or_create_collection(COLLECTION_NAME)
        return ChromaVectorStore(chroma_collection=collection)

    def rebuild_collection(self) -> ChromaVectorStore:
        """Replace the configured collection and return a new vector store.

        Args:
            None.

        Returns:
            A `ChromaVectorStore` backed by the newly created collection.
        """
        try:
            self.client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

        collection = self.client.get_or_create_collection(COLLECTION_NAME)
        return ChromaVectorStore(chroma_collection=collection)
