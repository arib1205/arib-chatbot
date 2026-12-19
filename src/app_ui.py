import os

import streamlit as st

from src.config import (
    APP_CAPTION,
    APP_ICON,
    APP_TITLE,
    CHAT_MODE,
    SIMILARITY_TOP_K,
)
from src.index_service import build_or_load_index


def configure_page() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
    )
    st.title(APP_TITLE)
    st.caption(APP_CAPTION)


def require_api_key() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        st.error(
            "OPENAI_API_KEY is not set. Add it to a `.env` file before starting the app."
        )
        st.stop()


def render_sidebar() -> None:
    with st.sidebar:
        st.header("Profile")
        st.write("Chat with the information in `data/`.")

        if st.button("Rebuild index", use_container_width=True):
            st.session_state.pop("chat_engine", None)
            st.session_state.pop("index_status", None)
            st.session_state.force_rebuild = True
            st.rerun()

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def initialize_chatbot() -> None:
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
            )
            st.session_state.index_status = status
        except Exception as exc:
            st.error(f"Could not initialize the chatbot: {exc}")
            st.stop()


def render_chat_history() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_prompt() -> None:
    prompt = st.chat_input("Ask me about your profile")
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.chat_engine.chat(prompt)
        st.markdown(str(response))

    st.session_state.messages.append(
        {"role": "assistant", "content": str(response)}
    )


def run_app() -> None:
    configure_page()
    require_api_key()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    render_sidebar()
    initialize_chatbot()
    st.success(st.session_state.index_status)
    render_chat_history()
    handle_prompt()
