import hashlib
import json
from pathlib import Path

import chromadb
from llama_index.core import Settings, SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.vector_stores.chroma import ChromaVectorStore


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
CHROMA_DIR = ROOT_DIR / "storage" / "chroma"
MANIFEST_PATH = ROOT_DIR / "storage" / "manifest.json"
COLLECTION_NAME = "personal_bio"


def _configure_models() -> None:
    Settings.llm = OpenAI(model="gpt-4o-mini", temperature=0.2)
    Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small")


def _markdown_files() -> list[Path]:
    if not DATA_DIR.exists():
        return []
    return sorted(
        path for path in DATA_DIR.rglob("*") if path.is_file() and path.suffix.lower() == ".md"
    )


def _content_manifest() -> dict[str, str]:
    manifest = {}
    for path in _markdown_files():
        relative_path = path.relative_to(DATA_DIR).as_posix()
        manifest[relative_path] = hashlib.sha256(path.read_bytes()).hexdigest()
    return manifest


def _load_saved_manifest() -> dict[str, str]:
    if not MANIFEST_PATH.exists():
        return {}
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save_manifest(manifest: dict[str, str]) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def _get_collection(client: chromadb.PersistentClient):
    try:
        return client.get_collection(COLLECTION_NAME)
    except Exception:
        return client.create_collection(COLLECTION_NAME)


def build_or_load_index(force_rebuild: bool = False) -> tuple[VectorStoreIndex, str]:
    _configure_models()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    markdown_files = _markdown_files()
    if not markdown_files:
        raise ValueError(
            "No Markdown files found. Add at least one `.md` file to the `data/` folder."
        )

    current_manifest = _content_manifest()
    saved_manifest = _load_saved_manifest()
    needs_rebuild = force_rebuild or current_manifest != saved_manifest

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    if needs_rebuild:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

        collection = client.get_or_create_collection(COLLECTION_NAME)
        vector_store = ChromaVectorStore(chroma_collection=collection)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        documents = SimpleDirectoryReader(
            input_dir=str(DATA_DIR),
            recursive=True,
            required_exts=[".md"],
        ).load_data()

        VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=True,
        )
        _save_manifest(current_manifest)
        status = f"Built the index from {len(markdown_files)} Markdown file(s)."
    else:
        collection = _get_collection(client)
        vector_store = ChromaVectorStore(chroma_collection=collection)
        status = f"Loaded the persistent index from {len(markdown_files)} Markdown file(s)."

    index = VectorStoreIndex.from_vector_store(vector_store)
    return index, status
