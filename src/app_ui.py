import os

import streamlit as st

from src.config import (
    APP_CAPTION,
    APP_ICON,
    APP_TITLE,
    CHAT_MODE,
    DAILY_QUESTION_LIMIT,
    MAX_INPUT_LENGTH,
    MINUTE_QUESTION_LIMIT,
    PROFILE_NAME,
    SIMILARITY_TOP_K,
)
from src.guardrails import (
    build_profile_system_prompt,
    check_usage,
)
from src.index_service import build_or_load_index


def configure_page() -> None:
    """Configure Streamlit page metadata and render the application heading.

    Args:
        None.

    Returns:
        None.
    """
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
    )
    st.title(APP_TITLE)
    st.caption(APP_CAPTION)


def require_api_key() -> None:
    """Stop the application with an actionable error when the API key is missing.

    Args:
        None.

    Returns:
        None. Streamlit stops execution when the key is absent.
    """
    if not os.getenv("OPENAI_API_KEY"):
        try:
            api_key = st.secrets["OPENAI_API_KEY"]
            if api_key:
                os.environ["OPENAI_API_KEY"] = api_key
        except Exception:
            pass

    if not os.getenv("OPENAI_API_KEY"):
        st.error(
            "OPENAI_API_KEY is not set. For local development, add it to `.env`. "
            "For Streamlit Community Cloud, add it under App secrets."
        )
        st.stop()


def render_sidebar() -> None:
    """Render profile controls for rebuilding the index and clearing chat history.

    Args:
        None.

    Returns:
        None.
    """
    with st.sidebar:
        st.header("Profile")
        st.write(f"Chat with {PROFILE_NAME}'s information in `data/`.")

        if st.button("Rebuild index", use_container_width=True):
            st.session_state.pop("chat_engine", None)
            st.session_state.pop("index_status", None)
            st.session_state.force_rebuild = True
            st.rerun()

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def initialize_chatbot() -> None:
    """Create or reuse the session chat engine and persistent index.

    Args:
        None.

    Returns:
        None. State is stored in Streamlit's `st.session_state`.
    """
    if "chat_engine" in st.session_state:
        return

    with st.spinner("Loading the persistent profile index..."):
        try:
            index, status = build_or_load_index(
                force_rebuild=st.session_state.pop("force_rebuild", False)
            )
            st.session_state.chat_engine = index.as_chat_engine(
                chat_mode=CHAT_MODE,
                similarity_top_k=SIMILARITY_TOP_K,
                system_prompt=build_profile_system_prompt(PROFILE_NAME),
            )
            st.session_state.index_status = status
        except Exception as exc:
            st.error(f"Could not initialize the chatbot: {exc}")
            st.stop()


def render_chat_history() -> None:
    """Render all previously submitted user and assistant messages.

    Args:
        None.

    Returns:
        None.
    """
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_prompt() -> None:
    """Accept a chat prompt, generate an answer, and update the session history.

    Args:
        None.

    Returns:
        None.
    """
    prompt = st.chat_input("Ask me about your profile")
    if not prompt:
        return

    usage_response = check_usage(
        st.session_state,
        prompt,
        daily_limit=DAILY_QUESTION_LIMIT,
        minute_limit=MINUTE_QUESTION_LIMIT,
        max_input_length=MAX_INPUT_LENGTH,
    )
    if usage_response:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": usage_response}
        )
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            st.markdown(usage_response)
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = st.session_state.chat_engine.stream_chat(prompt)
        full_text = st.write_stream(response.response_gen)

    st.session_state.messages.append(
        {"role": "assistant", "content": full_text}
    )


def run_app() -> None:
    """Run the complete Streamlit application UI.

    Args:
        None.

    Returns:
        None.
    """
    configure_page()
    require_api_key()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    render_sidebar()
    initialize_chatbot()
    st.success(st.session_state.index_status)
    render_chat_history()
    handle_prompt()
