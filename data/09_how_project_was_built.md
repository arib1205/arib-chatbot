# How This Project Was Built

This project is a retrieval-augmented generation (RAG) chatbot that answers
questions about Arib Alimuddin Patel's professional profile. It combines
Markdown profile data, vector search, a large language model, and a Streamlit
chat interface.

## Project goal

The goal is to turn scattered career documents into an interactive and
conversational knowledge base. Visitors can ask natural-language questions
about Arib's experience, skills, projects, education, and career history
instead of searching individual documents manually.

## Application technology

The project uses the following technologies:

- **Streamlit** for the web interface and chat experience
- **LlamaIndex** for document loading, embeddings, indexing, and chat
- **OpenAI** for text embeddings and answer generation
- **Chroma** for persistent local vector storage
- **Python** for application logic and configuration
- **pytest** for unit and integration testing

The primary chat model is `gpt-4o-mini`. The application creates embeddings
with `text-embedding-3-small`.

## Source data

The source information is stored as Markdown files in the `data/` directory.
Each file represents a section of Arib's professional profile, including:

- Profile summary
- Citrix Secure Private Access
- FedRAMP and FIPS compliance
- AI-assisted SDLC platform
- Citrix Endpoint Management
- Skills
- Education
- Career timeline
- Project implementation details

Keeping the knowledge base in Markdown makes the content easy to review,
maintain, and update without changing application code.

## Application flow

1. Streamlit starts the application from `app.py`.
2. The application checks that `OPENAI_API_KEY` is configured.
3. Markdown files are discovered from the `data/` directory.
4. The application creates a content manifest containing hashes of those files.
5. It compares the current manifest with `storage/manifest.json`.
6. If the content has changed, it rebuilds the Chroma vector collection.
7. If the content is unchanged, it loads the existing persistent collection.
8. A chat engine searches the most relevant profile documents for each question.
9. Retrieved context is sent to the language model to generate an answer.
10. Streamlit displays the response and maintains chat history in the session.

## Vector indexing

When an index rebuild is needed, `src/index_builder.py` loads the Markdown
documents with `SimpleDirectoryReader`. LlamaIndex splits the documents into
retrievable nodes, uses OpenAI embeddings to convert the content into vectors,
and stores those vectors in Chroma.

The application normally rebuilds only when source files change. A rebuild can
also be triggered manually from the **Rebuild index** button in the Streamlit
sidebar.

`src/content_manifest.py` tracks file hashes. `src/vector_store.py` manages
the Chroma collection. `src/index_service.py` coordinates configuration,
index loading, and rebuilding.

## Chat behavior

The user interface is implemented in `src/app_ui.py`. It provides:

- A Streamlit page title and caption
- A profile sidebar
- Session chat history
- A manual index rebuild button
- A clear-chat button
- Streamed responses
- Usage limit messages

The chat engine uses the `condense_plus_context` mode and retrieves the
configured number of similar profile sections for each question. A profile
system prompt instructs the model to answer from the supplied career context
and avoid inventing unsupported information.

## Configuration and guardrails

`src/config.py` contains application constants such as profile name, model
names, retrieval settings, usage limits, and page text.

`src/guardrails.py` provides profile-specific prompt guidance and usage
checks. The application limits input size and applies per-minute and daily
question limits to reduce excessive API usage.

The OpenAI API key is loaded from environment variables during local
development or from Streamlit Secrets in Streamlit Community Cloud.

## Local setup

The application can be run locally with a Python virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

The real OpenAI key belongs in `.env`, while `.env.example` is a safe template
that contains no credentials.

## Testing

The test suite is organized into unit and integration tests:

- Unit tests validate individual modules and guardrail behavior.
- Integration tests exercise manifest workflows and the real Chroma adapter
  using temporary directories.
- Integration tests do not require live OpenAI requests.

Run the test suite with:

```bash
python -m pytest
```

## Deployment

The application is deployed on Streamlit Community Cloud from the
`arib1205/arib-chatbot` GitHub repository. Streamlit runs `app.py` on the
`main` branch and reads `OPENAI_API_KEY` from App secrets.

GitHub is the deployment source of truth. Code and Markdown updates are pushed
to the repository, and Streamlit Community Cloud detects the changes and
redeploys the app.
