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


def configure_page() -> None:
    """Configure Streamlit page metadata.

    Args:
        None.

    Returns:
        None.
    """
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    sidebar_visibility_css = ""
    if not is_development_mode():
        sidebar_visibility_css = """
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                visibility: hidden;
                display: none;
            }
        """
    st.markdown(
        """
        <style>
            html, body {
                background: #090b14;
            }
            [data-testid="stAppViewContainer"] {
                background: #090b14;
                opacity: 0;
            }
            [data-testid="stBottomBlockContainer"],
            [data-testid="stBottomBlockContainer"] > div,
            .st-emotion-cache-1tfdfrn {
                background: #090b14 !important;
            }
            [data-testid="stButton"],
            [data-testid="stChatInput"] {
                visibility: hidden;
            }
            __SIDEBAR_VISIBILITY_CSS__
        </style>
        """.replace("__SIDEBAR_VISIBILITY_CSS__", sidebar_visibility_css),
        unsafe_allow_html=True,
    )


def render_landing_page() -> None:
    """Render an animated welcome screen with a central entry button."""
    st.markdown(
        """
        <style>
            [data-testid="stAppViewContainer"] {
                background:
                    radial-gradient(circle at 20% 20%, rgba(99, 102, 241, 0.15), transparent 28rem),
                    radial-gradient(circle at 80% 75%, rgba(168, 85, 247, 0.14), transparent 30rem),
                    #090b14;
                opacity: 1;
                animation: landing-reveal 180ms ease-out both;
            }
            [data-testid="stBottomBlockContainer"],
            [data-testid="stBottomBlockContainer"] > div,
            .st-emotion-cache-1tfdfrn {
                background: #090b14 !important;
            }
            [data-testid="stHeader"] {
                background: transparent;
            }
            [data-testid="stToolbar"] {
                visibility: hidden;
            }
            [data-testid="stButton"] {
                visibility: visible;
                display: block;
            }
            .block-container {
                max-width: 1100px;
                padding-top: 2.5rem;
            }
            .welcome-shell {
                min-height: 68vh;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                text-align: center;
                color: #f8fafc;
                position: relative;
                overflow: hidden;
            }
            .welcome-loading {
                margin: 1.25rem auto 0;
                padding: 0.85rem 1rem;
                max-width: 20rem;
                border: 1px solid rgba(165, 180, 252, 0.10);
                border-radius: 16px;
                background: rgba(15, 18, 34, 0.78);
                color: #b8c2d6;
                text-align: center;
                opacity: 0;
                animation: welcome-loading-delay 180ms ease-out 800ms forwards;
            }
            .orb {
                position: absolute;
                width: 13rem;
                height: 13rem;
                border-radius: 999px;
                filter: blur(2px);
                opacity: 0.16;
                animation: drift 9s ease-in-out infinite alternate;
            }
            .orb-one {
                left: 8%;
                top: 12%;
                background: #6366f1;
            }
            .orb-two {
                right: 5%;
                bottom: 8%;
                background: #a855f7;
                animation-delay: -4s;
            }
            .welcome-kicker {
                margin-bottom: 1rem;
                color: #a5b4fc;
                font-size: 0.78rem;
                font-weight: 800;
                letter-spacing: 0.22em;
                text-transform: uppercase;
                animation: rise 0.8s ease-out both;
            }
            .welcome-title {
                max-width: 820px;
                margin: 0;
                font-size: clamp(3.2rem, 8vw, 7rem);
                line-height: 0.92;
                letter-spacing: -0.065em;
                background: linear-gradient(135deg, #ffffff 15%, #c7d2fe 55%, #d8b4fe 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                animation: rise 0.9s 0.12s ease-out both;
            }
            .welcome-subtitle {
                max-width: 610px;
                margin: 1.5rem auto 0;
                color: #cbd5e1;
                font-size: clamp(1rem, 2vw, 1.25rem);
                line-height: 1.65;
                animation: rise 0.9s 0.24s ease-out both;
            }
            .landing-actions {
                margin-top: 2.25rem;
                animation: rise 0.9s 0.36s ease-out both;
            }
            .landing-start {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                min-width: 210px;
                min-height: 58px;
                width: 210px;
                box-sizing: border-box;
                border: 1px solid rgba(255, 255, 255, 0.22);
                border-radius: 999px;
                background: linear-gradient(135deg, #6366f1, #9333ea);
                color: #ffffff;
                font-size: 1.02rem;
                font-weight: 800;
                line-height: 58px;
                text-decoration: none;
                cursor: pointer;
                user-select: none;
                box-shadow: 0 16px 45px rgba(99, 102, 241, 0.38);
                transition: transform 180ms ease, box-shadow 180ms ease;
            }
            .landing-start:hover {
                transform: translateY(-3px) scale(1.02);
                border-color: rgba(255, 255, 255, 0.42);
                box-shadow: 0 20px 55px rgba(147, 51, 234, 0.48);
                color: #ffffff;
            }
            [data-testid="stButton"] button {
                min-width: 210px;
                min-height: 58px;
                border: 1px solid rgba(255, 255, 255, 0.22);
                border-radius: 999px;
                background: linear-gradient(135deg, #6366f1, #9333ea);
                color: #ffffff;
                font-size: 1.02rem;
                font-weight: 800;
                box-shadow: 0 16px 45px rgba(99, 102, 241, 0.38);
                transition: transform 180ms ease, box-shadow 180ms ease;
            }
            [data-testid="stButton"] button:hover {
                transform: translateY(-3px) scale(1.02);
                border-color: rgba(255, 255, 255, 0.42);
                box-shadow: 0 20px 55px rgba(147, 51, 234, 0.48);
                color: #ffffff;
            }
            [data-testid="stButton"] button:focus {
                box-shadow: 0 0 0 4px rgba(165, 180, 252, 0.22);
            }
            @keyframes rise {
                from { opacity: 0; transform: translateY(22px); }
                to { opacity: 1; transform: translateY(0); }
            }
            @keyframes landing-reveal {
                from { opacity: 0; }
                to { opacity: 1; }
            }
            @keyframes welcome-loading-delay {
                from { opacity: 0; }
                to { opacity: 1; }
            }
            @keyframes drift {
                from { transform: translate3d(-12px, -8px, 0) scale(0.92); }
                to { transform: translate3d(18px, 14px, 0) scale(1.08); }
            }
            @media (max-width: 640px) {
                html,
                body,
                [data-testid="stAppViewContainer"],
                [data-testid="stMain"],
                [data-testid="stMainBlockContainer"],
                [data-testid="stAppScrollToBottomContainer"] {
                    height: 100dvh !important;
                    max-height: 100dvh !important;
                    overflow: hidden !important;
                }
                [data-testid="stHeader"],
                [data-testid="stToolbar"],
                [data-testid="stAppDeployButton"],
                [data-testid="stStatusWidget"],
                [data-testid="stAppRunningIndicator"],
                [data-testid="stDecoration"] {
                    visibility: hidden !important;
                    display: none !important;
                    height: 0 !important;
                    min-height: 0 !important;
                    overflow: hidden !important;
                }
                .block-container {
                    width: 100%;
                    height: calc(100dvh - env(safe-area-inset-top) - env(safe-area-inset-bottom));
                    max-height: calc(100dvh - env(safe-area-inset-top) - env(safe-area-inset-bottom));
                    padding: calc(0.5rem + env(safe-area-inset-top)) 1rem calc(0.5rem + env(safe-area-inset-bottom));
                    overflow: hidden;
                }
                .welcome-shell {
                    height: calc(100dvh - 170px - env(safe-area-inset-top) - env(safe-area-inset-bottom));
                    min-height: 0;
                    width: 100%;
                }
                .welcome-kicker {
                    margin-bottom: 0.65rem;
                    font-size: 0.68rem;
                }
                .welcome-title {
                    font-size: clamp(2.65rem, 14vw, 3.5rem);
                    line-height: 0.95;
                }
                .welcome-subtitle {
                    margin-top: 0.75rem;
                    font-size: 0.95rem;
                    line-height: 1.45;
                }
                .landing-actions {
                    margin-top: 0.75rem;
                }
                [data-testid="stButton"] button {
                    min-width: 170px;
                    max-width: calc(100vw - 2rem);
                    min-height: 52px;
                }
                .orb {
                    width: 7rem;
                    height: 7rem;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <main class="welcome-shell">
            <div class="orb orb-one"></div>
            <div class="orb orb-two"></div>
            <div class="welcome-kicker">Welcome to my digital profile</div>
            <h1 class="welcome-title">Hi, I'm {PROFILE_NAME}.</h1>
            <p class="welcome-subtitle">
                Explore my experience, skills, projects, and career story
                through a conversation built around my profile.
            </p>
        </main>
        """,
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
    sidebar_css = ""
    if not is_development_mode():
        sidebar_css = """
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"] {
                display: none !important;
                visibility: hidden !important;
                width: 0 !important;
            }
        """

    st.markdown(
        """
        <style>
            [data-testid="stAppViewContainer"] {
                background:
                    radial-gradient(circle at 20% 20%, rgba(99, 102, 241, 0.15), transparent 28rem),
                    radial-gradient(circle at 80% 75%, rgba(168, 85, 247, 0.14), transparent 30rem),
                    #090b14;
                opacity: 1;
                animation: chat-reveal 180ms ease-out both;
            }
            [data-testid="stBottomBlockContainer"],
            [data-testid="stBottomBlockContainer"] > div,
            .st-emotion-cache-1tfdfrn {
                background:
                    radial-gradient(circle at 80% 80%, rgba(168, 85, 247, 0.14), transparent 22rem),
                    radial-gradient(circle at 20% 20%, rgba(99, 102, 241, 0.15), transparent 24rem),
                    #090b14 !important;
            }
            [data-testid="stHeader"] {
                background: transparent;
            }
            [data-testid="stToolbar"] {
                visibility: hidden;
            }
            [data-testid="stSidebar"],
            [data-testid="stChatInput"] {
                visibility: visible;
            }
            [data-testid="stStatusWidget"] {
                display: none !important;
            }
            [data-testid="stButton"] {
                visibility: hidden;
            }
            [data-testid="stButton"] {
                display: none !important;
            }
            [data-testid="stSidebar"] [data-testid="stButton"] {
                visibility: visible;
                display: block !important;
            }
            .block-container {
                max-width: 980px;
                padding-top: 2rem;
                padding-bottom: 9rem;
            }
            .chat-header {
                margin: 0.25rem 0 1.5rem;
                padding: 1.25rem 1.35rem;
                border: 1px solid rgba(165, 180, 252, 0.12);
                border-radius: 22px;
                background: linear-gradient(135deg, rgba(99, 102, 241, 0.14), rgba(168, 85, 247, 0.07));
                box-shadow: 0 18px 50px rgba(0, 0, 0, 0.16);
            }
            .chat-header-kicker {
                color: #a5b4fc;
                font-size: 0.72rem;
                font-weight: 800;
                letter-spacing: 0.16em;
                text-transform: uppercase;
            }
            .chat-header h1 {
                margin: 0.35rem 0 0.2rem;
                color: #f8fafc;
                font-size: clamp(1.8rem, 4vw, 2.6rem);
                letter-spacing: -0.04em;
            }
            .chat-header p {
                margin: 0;
                color: #b8c2d6;
                line-height: 1.55;
            }
            [data-testid="stSidebar"] {
                background: rgba(10, 12, 24, 0.92);
                border-right: 1px solid rgba(165, 180, 252, 0.10);
            }
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] p {
                color: #e2e8f0;
            }
            [data-testid="stChatMessage"] {
                width: fit-content;
                max-width: 82%;
                border: 1px solid rgba(165, 180, 252, 0.10);
                border-radius: 20px;
                margin: 0.55rem 0;
                padding: 0.45rem 1rem;
                background: rgba(15, 18, 34, 0.78);
                box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12);
            }
            .chat-row {
                display: flex;
                width: 100%;
                margin: 0.65rem 0;
            }
            .chat-row-user {
                justify-content: flex-end;
            }
            .chat-row-assistant {
                justify-content: flex-start;
            }
            .chat-bubble {
                max-width: 78%;
                padding: 0.75rem 1rem;
                color: #e5e7eb;
                font-size: 0.98rem;
                line-height: 1.65;
                overflow-wrap: anywhere;
                box-shadow: 0 12px 32px rgba(0, 0, 0, 0.14);
            }
            .chat-bubble-user {
                border-radius: 20px 20px 5px 20px;
                background: linear-gradient(135deg, rgba(99, 102, 241, 0.20), rgba(147, 51, 234, 0.12));
                border-color: rgba(165, 180, 252, 0.18);
                border: 1px solid rgba(165, 180, 252, 0.18);
                text-align: right;
            }
            .chat-bubble-assistant {
                border-radius: 20px 20px 20px 5px;
                background: rgba(15, 18, 34, 0.78);
                border: 1px solid rgba(165, 180, 252, 0.10);
                text-align: left;
            }
            .thinking-dots {
                display: inline-flex;
                align-items: center;
                gap: 0.32rem;
                height: 1.25rem;
            }
            .thinking-dots span {
                width: 0.42rem;
                height: 0.42rem;
                border-radius: 50%;
                background: #a5b4fc;
                animation: thinking-bounce 1.2s infinite ease-in-out;
            }
            .thinking-dots span:nth-child(2) {
                animation-delay: 0.16s;
            }
            .thinking-dots span:nth-child(3) {
                animation-delay: 0.32s;
            }
            @keyframes thinking-bounce {
                0%, 60%, 100% {
                    transform: translateY(0);
                    opacity: 0.45;
                }
                30% {
                    transform: translateY(-0.28rem);
                    opacity: 1;
                }
            }
            @keyframes chat-reveal {
                from { opacity: 0; }
                to { opacity: 1; }
            }
            [data-testid="stChatMessage"] p,
            [data-testid="stChatMessage"] li {
                color: #e5e7eb;
                line-height: 1.65;
            }
            [data-testid="stChatInput"] {
                border: 1px solid rgba(165, 180, 252, 0.16);
                border-radius: 22px;
                background: rgba(15, 18, 34, 0.96);
                box-shadow: 0 16px 50px rgba(0, 0, 0, 0.34);
            }
            [data-testid="stChatInput"] textarea {
                color: #f8fafc;
                caret-color: #a5b4fc;
            }
            [data-testid="stChatInput"] textarea::placeholder {
                color: #94a3b8;
            }
            [data-testid="stChatInput"] button {
                color: #c7d2fe;
            }
            [data-testid="stSidebar"] [data-testid="stButton"] button {
                border: 1px solid rgba(165, 180, 252, 0.12);
                border-radius: 12px;
                background: rgba(99, 102, 241, 0.08);
                color: #e2e8f0;
                box-shadow: none;
            }
            [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
                transform: none;
                border-color: rgba(165, 180, 252, 0.30);
                background: rgba(99, 102, 241, 0.16);
            }
            @media (max-width: 640px) {
                .block-container {
                    padding-top: 1rem;
                    padding-bottom: 8rem;
                }
                .chat-header {
                    padding: 1rem;
                    border-radius: 18px;
                }
                .chat-bubble {
                    max-width: 88%;
                }
                [data-testid="stChatInput"] textarea {
                    min-height: 44px;
                    font-size: 16px !important;
                    -webkit-text-size-adjust: 100%;
                    text-size-adjust: 100%;
                    transform: none;
                }
                [data-testid="stChatInput"] textarea::placeholder {
                    font-size: 16px;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
    if sidebar_css:
        st.markdown(
            f"<style>{sidebar_css}</style>",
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
        f"""
        <header class="chat-header">
            <div class="chat-header-kicker">Profile conversation</div>
            <h1>{APP_TITLE}</h1>
            <p>{APP_CAPTION}</p>
        </header>
        """,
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
        f'<div class="chat-row {row_class}">'
        f'<div class="chat-bubble {bubble_class}">{safe_content}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def render_thinking_indicator(row_placeholder) -> None:
    """Render an animated assistant thinking indicator."""
    row_placeholder.markdown(
        '<div class="chat-row chat-row-assistant">'
        '<div class="chat-bubble chat-bubble-assistant" '
        'role="status" aria-label="Assistant is thinking">'
        '<span class="thinking-dots" aria-hidden="true">'
        "<span></span><span></span><span></span>"
        "</span></div></div>",
        unsafe_allow_html=True,
    )


def render_keyboard_dismissal_helper() -> None:
    """Dismiss the mobile on-screen keyboard when a chat prompt is submitted."""
    st.html(
        """
        <script>
        (() => {
          const dismissKeyboard = () => {
            const blurActiveChatInput = () => {
              const chatInput = document.querySelector(
                '[data-testid="stChatInput"] textarea'
              );
              if (chatInput) {
                chatInput.blur();
              }
            };

            window.setTimeout(blurActiveChatInput, 0);
            window.requestAnimationFrame(blurActiveChatInput);
            window.setTimeout(blurActiveChatInput, 50);
            window.setTimeout(blurActiveChatInput, 200);
          };

          const isChatSubmitEvent = (event) => (
            event.target.closest?.('[data-testid="stChatInput"] button') ||
            (
              event.key === "Enter" &&
              !event.shiftKey &&
              event.target.closest?.('[data-testid="stChatInput"]')
            )
          );

          for (const eventName of ["click", "keydown"]) {
            document.addEventListener(eventName, (event) => {
              if (isChatSubmitEvent(event)) {
                dismissKeyboard();
              }
            }, true);
          }

          document.addEventListener("submit", (event) => {
            if (event.target.closest?.('[data-testid="stChatInput"]')) {
              dismissKeyboard();
            }
          }, true);
        })();
        </script>
        """,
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
            f'<div class="chat-row chat-row-assistant">'
            f'<div class="chat-bubble chat-bubble-assistant">{safe_content}</div>'
            "</div>",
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
    require_api_key()

    if "chat_started" not in st.session_state:
        st.session_state.chat_started = False

    if not st.session_state.chat_started:
        render_landing_page()
        loading_placeholder = st.empty()
        loading_placeholder.markdown(
            '<div class="welcome-loading" role="status">Preparing the conversation...</div>',
            unsafe_allow_html=True,
        )
        initialize_chatbot()
        loading_placeholder.empty()
        return

    render_chat_styles()
    initialize_chatbot()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    render_chat_header()
    render_sidebar()
    if is_development_mode():
        with st.sidebar:
            st.caption("Development")
            st.code(st.session_state.index_status)
    render_chat_history()
    handle_prompt()
