# RAG-based Personal Bio AI Chatbot

An intelligent, locally persistent AI chatbot that turns your professional profile into an interactive knowledge base. Built with Streamlit, LlamaIndex, OpenAI, and Chroma, it answers questions from your Markdown career documents using fast semantic search and contextual conversation.

## Project Overview

### Problem

Professional profiles often live across scattered documents, making it difficult to quickly find experience, skills, projects, or career information. Traditional keyword search cannot understand questions or connect related information.

### Solution

Personal Bio AI converts Markdown profile documents into searchable vector embeddings and uses retrieval-augmented generation (RAG) to produce relevant, conversational answers grounded in the profile content.

### What It Does

- Answers natural-language questions about experience, skills, projects, and career goals
- Searches semantically instead of relying only on exact keywords
- Maintains an interactive chat history within the Streamlit session
- Detects profile changes and rebuilds the local search index automatically
- Stores embeddings in a persistent Chroma database

## Setup

1. Create and activate a Python 3.10+ virtual environment (3.12 recommended):

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

   If `python3.12` is not available, first install Python 3.12 (for example,
   with `brew install python@3.12`) or use another installed Python 3.10+
   interpreter instead. Do not run `source .venv/bin/activate` until the
   virtual environment has been created.

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure your OpenAI API key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace `your-openai-api-key` with a real key.

   To show index status for local development, also add:

   ```bash
   APP_ENV=development
   ```

4. Put your biography in Markdown files inside `data/`. The included `data/profile.md` is a template.

5. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy to Streamlit Community Cloud

1. Commit and push this repository to GitHub.
2. Open Streamlit Community Cloud and choose **Create app**.
3. Select this repository, the `main` branch, and `app.py` as the main file.
4. In **Advanced settings > Secrets**, add:

   ```toml
   OPENAI_API_KEY="your-openai-api-key"
   ```

5. Deploy the app. The app will create its Chroma index in Streamlit's ephemeral
   filesystem on first startup; the included Markdown files are the source of truth.

## Deploy to Render

The repository includes `render.yaml`, so a Render Blueprint is the quickest setup:

1. Commit and push the repository to GitHub.
2. In Render, select **New > Blueprint**.
3. Connect the repository and choose the `main` branch.
4. Review the proposed `arib-chatbot` web service and the `arib-storage` disk.
5. Add `OPENAI_API_KEY` in Render's environment variables and set it to a valid OpenAI API key.
6. Apply the Blueprint and wait for the build and deploy to finish.

The Blueprint uses:

- Python and `requirements.txt`
- `streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true`
- a persistent 1 GB disk mounted at `/var/data`
- `/_stcore/health` as the health check

Render will set `PORT` automatically. Do not set a fixed port. The `STORAGE_DIR`
environment variable keeps the Chroma index and content manifest on the persistent
disk. If you later remove the disk or redeploy on Render's free plan, the index is
ephemeral and will rebuild on startup.

For a manual Render web service instead of a Blueprint, use:

- **Runtime:** Python
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true`
- **Environment variable:** `OPENAI_API_KEY`
- **Health check path:** `/_stcore/health`

### macOS setup troubleshooting

If this command:

```bash
source .venv/bin/activate
```

returns `source: no such file or directory: .venv/bin/activate`, run this from
the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Confirm that the prompt shows `(.venv)` or verify the environment with:

```bash
python --version
which python
```

## How indexing works

The app stores embeddings in `storage/chroma/`. On startup it hashes the Markdown files and rebuilds only when the files change. Use **Rebuild index** in the sidebar to force a manual rebuild.

### Running tests

Run tests inside the activated virtual environment so pytest uses the project's
Python interpreter and dependencies:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
```

Tests are organized under `tests/unit/` and `tests/integration/`. Unit tests isolate
individual functions and modules. Integration tests use temporary directories and
a real local Chroma database without calling external OpenAI services.

### Application flow

```mermaid
flowchart TD
    A[Streamlit app starts] --> B[Load .env and validate OPENAI_API_KEY]
    B --> C[Read Markdown files from data/]
    C --> D[Generate current content manifest]
    D --> E{Manifest changed or rebuild requested?}

    E -->|Yes| F[Delete personal_bio Chroma collection]
    F --> G[Create documents with SimpleDirectoryReader]
    G --> H[Split documents into nodes]
    H --> I[Generate embeddings with text-embedding-3-small]
    I --> J[Store nodes and vectors in storage/chroma/]
    J --> K[Save new manifest to storage/manifest.json]

    E -->|No| L[Open existing personal_bio Chroma collection]
    K --> M[Create VectorStoreIndex wrapper]
    L --> M
    M --> N[Create chat engine]
    N --> O[User submits a question]
    O --> P[Convert question into an embedding]
    P --> Q[Search for similar profile content in Chroma]
    Q --> R[Send question and retrieved context to gpt-6-luna]
    R --> S[Return streamed response to Streamlit chat]
```

### System architecture

```mermaid
flowchart LR
    subgraph UI["Streamlit UI"]
        A[app.py]
        B[src/app_ui.py]
    end

    subgraph Services["Application services"]
        C[src/index_service.py]
        D[src/index_builder.py]
        E[src/content_manifest.py]
    end

    subgraph Storage["Local persistence"]
        F[data/*.md]
        G[storage/manifest.json]
        H[storage/chroma/]
    end

    subgraph External["External APIs"]
        I[OpenAI embeddings]
        J[OpenAI chat model]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    E --> G
    C --> H
    D --> I
    C --> J
    B --> J

    subgraph Config["Configuration"]
        K[src/config.py]
    end

    subgraph Database["Database adapter"]
        L[src/vector_store.py]
    end

    C --> L
    L --> H
    K --> A
    K --> C
    K --> D
    K --> L
```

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