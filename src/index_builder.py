from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex

from src.config import DATA_DIR, MARKDOWN_EXTENSION
from src.content_manifest import markdown_files
from src.vector_store import ChromaStore


def validate_data_directory(data_dir=DATA_DIR) -> list:
    """Ensure the data directory exists and contains at least one Markdown file.

    Args:
        data_dir: Directory containing source Markdown files.

    Returns:
        A sorted list of discovered Markdown file paths.

    Raises:
        ValueError: If no Markdown files are found.
    """
    data_dir.mkdir(parents=True, exist_ok=True)
    files = markdown_files(data_dir)
    if not files:
        raise ValueError(
            f"No Markdown files found. Add at least one `{MARKDOWN_EXTENSION}` "
            "file to the `data/` folder."
        )
    return files


def build_index(store: ChromaStore, data_dir=DATA_DIR) -> int:
    """Rebuild the Chroma collection from Markdown documents.

    Args:
        store: Chroma storage adapter used to replace the collection.
        data_dir: Directory containing the source Markdown documents.

    Returns:
        The number of documents loaded from the data directory.
    """
    vector_store = store.rebuild_collection()
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    documents = SimpleDirectoryReader(
        input_dir=str(data_dir),
        recursive=True,
        required_exts=[MARKDOWN_EXTENSION],
    ).load_data()

    VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        show_progress=True,
    )
    return len(documents)
