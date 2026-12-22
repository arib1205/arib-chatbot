from llama_index.core import Settings, VectorStoreIndex
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

from src.config import (
    CHROMA_DIR,
    DATA_DIR,
    EMBEDDING_MODEL,
    LLM_MODEL,
    LLM_REASONING_EFFORT,
    LLM_TEMPERATURE,
    MANIFEST_PATH,
)
from src.content_manifest import (
    content_manifest,
    load_manifest,
    save_manifest,
)
from src.index_builder import build_index, validate_data_directory
from src.vector_store import ChromaStore


def configure_models() -> None:
    """Configure the LlamaIndex language model and embedding model.

    Args:
        None.

    Returns:
        None. Configuration is applied to global LlamaIndex `Settings`.
    """
    Settings.llm = OpenAI(
        model=LLM_MODEL,
        temperature=LLM_TEMPERATURE,
        reasoning_effort=LLM_REASONING_EFFORT,
    )
    Settings.embed_model = OpenAIEmbedding(model=EMBEDDING_MODEL)


def build_or_load_index(force_rebuild: bool = False) -> tuple[VectorStoreIndex, str]:
    """Build the index after source changes or load the persisted index.

    Args:
        force_rebuild: If True, replace the vector collection even when source
            content matches the saved manifest.

    Returns:
        A tuple containing:

        - A `VectorStoreIndex` backed by the Chroma collection.
        - A status string describing whether the collection was built or loaded.

    Raises:
        ValueError: If the data directory contains no Markdown files.
        Exception: If model configuration, Chroma, or index creation fails.
    """
    configure_models()
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    markdown_files = validate_data_directory()
    current_manifest = content_manifest(DATA_DIR)
    saved_manifest = load_manifest(MANIFEST_PATH)
    needs_rebuild = force_rebuild or current_manifest != saved_manifest

    store = ChromaStore()
    if needs_rebuild:
        build_index(store)
        save_manifest(MANIFEST_PATH, current_manifest)
        status = f"Built the index from {len(markdown_files)} Markdown file(s)."
    else:
        status = f"Loaded the persistent index from {len(markdown_files)} Markdown file(s)."

    index = VectorStoreIndex.from_vector_store(store.get_vector_store())
    return index, status
