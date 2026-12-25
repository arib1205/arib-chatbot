import os
import html
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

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


load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def read_asset(relative_path: str) -> str:
    """Read a UI asset relative to the project root."""
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def render_style(relative_path: str, replacements: dict[str, str] | None = None) -> None:
    """Render a CSS file inside Streamlit."""
    css = read_asset(relative_path)
    for placeholder, value in (replacements or {}).items():
        css = css.replace(placeholder, value)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def render_template(relative_path: str, replacements: dict[str, str] | None = None) -> str:
    """Read an HTML template and apply simple placeholders."""
    markup = read_asset(relative_path)
    for placeholder, value in (replacements or {}).items():
        markup = markup.replace(placeholder, value)
    return markup


def configure_page() -> None:
    """Configure Streamlit page metadata."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    render_style("static/css/base.css")
    if not is_development_mode():
        st.markdown(
            """
            <style>
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                visibility: hidden;
                display: none;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


def render_landing_page() -> None:
    """Render an animated welcome screen with a central entry button."""
    render_style("static/css/landing.css")
    st.markdown(
        render_template(
            "src/templates/landing.html",
            {"__PROFILE_NAME__": PROFILE_NAME},
        ),
        unsafe_allow_html=True,
    )

    left, center, right = st.columns([1, 1, 1])
    with center:
        st.markdown('<div class="landing-actions">', unsafe_allow_html=True)
        st.button(
            "Start chatting",
            use_container_width=True,
            on_click=lambda: st.session_state.update(chat_started=True),
        )
        st.markdown("</div>", unsafe_allow_html=True)


def render_chat_styles() -> None:
    """Apply the shared visual theme to the chat interface."""
    render_style("static/css/chat.css")
    if not is_development_mode():
        st.markdown(
            """
            <style>
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                display: none !important;
                visibility: hidden !important;
                width: 0 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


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
            "For Render or Streamlit Community Cloud, configure it in the service secrets."
        )
        st.stop()


def render_sidebar() -> None:
    """Render profile controls for rebuilding the index and clearing chat history.

    Args:
        None.

    Returns:
        None.
    """
    if not is_development_mode():
        return

    with st.sidebar:
        st.header("Profile")
        st.write(f"Chat with {PROFILE_NAME}'s information in `data/`.")

        if st.button("Back to welcome", use_container_width=True):
            st.session_state.chat_started = False
            st.query_params.clear()
            st.rerun()

        if st.button("Rebuild index", use_container_width=True):
            st.session_state.pop("chat_engine", None)
            st.session_state.pop("index_status", None)
            st.session_state.force_rebuild = True
            st.rerun()

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def is_development_mode() -> bool:
    """Return whether development-only diagnostics should be displayed."""
    return os.getenv("APP_ENV", "").strip().lower() in {
        "dev",
        "development",
        "local",
    }


def render_chat_header() -> None:
    """Render a polished profile chat heading."""
    st.markdown(
        render_template(
            "src/templates/chat_header.html",
            {
                "__APP_TITLE__": html.escape(APP_TITLE),
                "__APP_CAPTION__": html.escape(APP_CAPTION),
            },
        ),
        unsafe_allow_html=True,
    )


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
        render_chat_message(message["role"], message["content"])


def render_chat_message(role: str, content: str) -> None:
    """Render a message as an explicit left or right aligned chat bubble."""
    safe_content = html.escape(content).replace("\n", "<br>")
    row_class = "chat-row-user" if role == "user" else "chat-row-assistant"
    bubble_class = "chat-bubble-user" if role == "user" else "chat-bubble-assistant"
    st.markdown(
        render_template(
            "src/templates/chat_message.html",
            {
                "__ROW_CLASS__": row_class,
                "__BUBBLE_CLASS__": bubble_class,
                "__CONTENT__": safe_content,
            },
        ),
        unsafe_allow_html=True,
    )


def render_thinking_indicator(row_placeholder) -> None:
    """Render an animated assistant thinking indicator."""
    row_placeholder.markdown(
        render_template("src/templates/thinking_indicator.html"),
        unsafe_allow_html=True,
    )


def render_keyboard_dismissal_helper() -> None:
    """Restore desktop chat input focus and dismiss the mobile keyboard on submit."""
    st.html(
        render_template("src/templates/keyboard_dismissal.js"),
        unsafe_allow_javascript=True,
    )


def handle_prompt() -> None:
    """Accept a chat prompt, generate an answer, and update the session history.

    Args:
        None.

    Returns:
        None.
    """
    render_keyboard_dismissal_helper()
    prompt = st.chat_input("Ask me about Arib's profile")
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
        render_chat_message("user", prompt)
        render_chat_message("assistant", usage_response)
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    render_chat_message("user", prompt)

    row_placeholder = st.empty()
    render_thinking_indicator(row_placeholder)
    full_text = ""
    response = st.session_state.chat_engine.stream_chat(prompt)
    for chunk in response.response_gen:
        full_text += chunk
        safe_content = html.escape(full_text).replace("\n", "<br>")
        row_placeholder.markdown(
            render_template(
                "src/templates/chat_message.html",
                {
                    "__ROW_CLASS__": "chat-row-assistant",
                    "__BUBBLE_CLASS__": "chat-bubble-assistant",
                    "__CONTENT__": safe_content,
                },
            ),
            unsafe_allow_html=True,
        )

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

    if "chat_started" not in st.session_state:
        st.session_state.chat_started = False

    if not st.session_state.chat_started:
        render_landing_page()
        return

    render_chat_styles()
    require_api_key()
    render_chat_header()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    render_sidebar()
    initialize_chatbot()
    if is_development_mode():
        with st.sidebar:
            st.caption("Development")
            st.code(st.session_state.index_status)
    render_chat_history()
    handle_prompt()
