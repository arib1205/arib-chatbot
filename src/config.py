from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
CHROMA_DIR = ROOT_DIR / "storage" / "chroma"
MANIFEST_PATH = ROOT_DIR / "storage" / "manifest.json"

COLLECTION_NAME = "personal_bio"
MARKDOWN_EXTENSION = ".md"

LLM_MODEL = "gpt-4o-mini"
LLM_TEMPERATURE = 0.2
EMBEDDING_MODEL = "text-embedding-3-small"
PROFILE_NAME = "Arib Alimuddin Patel"

CHAT_MODE = "condense_plus_context"
SIMILARITY_TOP_K = 4

APP_TITLE = f"Hi there! I'm {PROFILE_NAME}"
APP_CAPTION = "Ask questions about my experience, skills, projects, and career goals."
APP_ICON = ":briefcase:"
