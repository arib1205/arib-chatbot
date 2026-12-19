# Personal Bio RAG Chatbot

A Streamlit chatbot that answers questions about a professional profile using Markdown biography files, LlamaIndex, OpenAI, and a persistent local Chroma vector database.

## Setup

1. Create and activate a Python 3.10+ virtual environment (3.12 recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure your OpenAI API key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace `your-openai-api-key` with a real key.

4. Put your biography in Markdown files inside `data/`. The included `data/profile.md` is a template.

5. Start the app:

   ```bash
   streamlit run app.py
   ```

## How indexing works

The app stores embeddings in `storage/chroma/`. On startup it hashes the Markdown files and rebuilds only when the files change. Use **Rebuild index** in the sidebar to force a manual rebuild.

## Project structure

- `app.py` loads environment settings and starts the Streamlit app.
- `src/app_ui.py` contains Streamlit page and chat UI behavior.
- `src/config.py` contains application paths, model names, and chat constants.
- `src/content_manifest.py` discovers Markdown files and tracks content changes.
- `src/vector_store.py` manages the persistent Chroma database.
- `src/index_builder.py` reads profile documents and builds the vector index.
- `src/index_service.py` configures LlamaIndex and coordinates index loading or rebuilding.

## Notes

Do not commit API keys or the generated `storage/` directory.