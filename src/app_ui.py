import os
import html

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
    )
    st.markdown(
        """
        <script>
            const viewport = document.querySelector('meta[name="viewport"]')
                || document.createElement("meta");
            if (!viewport.parentElement) {
                viewport.name = "viewport";
                document.head.appendChild(viewport);
            }
            viewport.content =
                "width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover";

            let themeColor = document.querySelector('meta[name="theme-color"]');
            if (!themeColor) {
                themeColor = document.createElement("meta");
                themeColor.name = "theme-color";
                document.head.appendChild(themeColor);
            }
            themeColor.content = "#090b14";

            let statusBar = document.querySelector(
                'meta[name="apple-mobile-web-app-status-bar-style"]'
            );
            if (!statusBar) {
                statusBar = document.createElement("meta");
                statusBar.name = "apple-mobile-web-app-status-bar-style";
                document.head.appendChild(statusBar);
            }
            statusBar.content = "black-translucent";
        </script>
        <style>
            html, body {
                background: #090b14;
                width: 100%;
                max-width: 100%;
                min-height: 100%;
                overflow-x: hidden;
                overscroll-behavior: none;
                -webkit-tap-highlight-color: transparent;
            }
            * {
                box-sizing: border-box;
            }
            [data-testid="stAppViewContainer"] {
                background: #090b14;
                opacity: 0;
                min-height: 100dvh;
                width: 100%;
                max-width: 100%;
                overflow-x: hidden;
            }
            [data-testid="stButton"],
            [data-testid="stChatInput"],
            [data-testid="stSidebar"] {
                visibility: hidden;
            }
        </style>
        """,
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
            @keyframes drift {
                from { transform: translate3d(-12px, -8px, 0) scale(0.92); }
                to { transform: translate3d(18px, 14px, 0) scale(1.08); }
            }
            @media (max-width: 640px) {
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
                    max-width: 100%;
                    padding: 1rem 1rem 2rem;
                }
                .welcome-shell {
                    min-height: 72dvh;
                    width: 100%;
                    padding: 1.25rem 0;
                }
                .welcome-kicker {
                    max-width: 100%;
                    font-size: 0.68rem;
                    line-height: 1.5;
                    letter-spacing: 0.14em;
                }
                .welcome-title {
                    max-width: 100%;
                    font-size: clamp(2.55rem, 13vw, 3.5rem);
                    line-height: 0.98;
                    overflow-wrap: anywhere;
                }
                .welcome-subtitle {
                    max-width: 100%;
                    padding: 0 0.25rem;
                    font-size: 0.98rem;
                    line-height: 1.55;
                }
                .landing-actions,
                [data-testid="stColumn"] {
                    width: 100%;
                }
                .orb { width: 8rem; height: 8rem; }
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
    st.markdown(
        """
        <style>
            [data-testid="stAppViewContainer"] {
                background:
                    radial-gradient(circle at 12% 8%, rgba(99, 102, 241, 0.12), transparent 28rem),
                    radial-gradient(circle at 88% 92%, rgba(168, 85, 247, 0.10), transparent 30rem),
                    #090b14;
                opacity: 1;
                animation: chat-reveal 180ms ease-out both;
                min-height: 100svh;
                min-height: 100dvh;
                width: 100%;
                max-width: 100%;
                overflow-x: hidden;
                overscroll-behavior: none;
            }
            [data-testid="stHeader"] {
                background: transparent;
            }
            [data-testid="stToolbar"] {
                visibility: hidden;
                display: none !important;
            }
            [data-testid="stFooter"],
            [data-testid="stAppDeployButton"],
            [data-testid="stStatusWidget"],
            [data-testid="stAppRunningIndicator"],
            [data-testid="stDecoration"],
            footer,
            footer:before,
            footer:after {
                visibility: hidden !important;
                display: none !important;
            }
            [data-testid="stSidebar"],
            [data-testid="stChatInput"] {
                visibility: visible;
            }
            [data-testid="stBottom"],
            [data-testid="stBottomBlockContainer"],
            [data-testid="stChatFloatingInputContainer"],
            [data-testid="stChatInputContainer"] {
                background: #090b14 !important;
                border: 0 !important;
                box-shadow: none !important;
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
                border: 1px solid rgba(165, 180, 252, 0.12);
                border-radius: 22px;
                background: rgba(9, 11, 20, 0.82) !important;
                backdrop-filter: blur(18px);
                -webkit-backdrop-filter: blur(18px);
                color-scheme: dark;
                box-shadow: 0 12px 38px rgba(0, 0, 0, 0.22);
            }
            [data-testid="stChatInput"] textarea {
                width: 100%;
                min-width: 0;
                resize: none;
                background: transparent !important;
                color: #f8fafc !important;
                -webkit-text-fill-color: #f8fafc;
                caret-color: #a5b4fc;
                font-size: 16px;
            }
            [data-testid="stChatInput"] textarea::placeholder {
                color: #94a3b8 !important;
                -webkit-text-fill-color: #94a3b8;
                opacity: 1;
            }
            [data-testid="stChatInput"] form,
            [data-testid="stChatInput"] [data-baseweb="textarea"] {
                width: 100%;
                max-width: 100%;
                background: transparent !important;
                border: 0;
                box-shadow: none;
            }
            [data-testid="stChatInput"] [data-baseweb="textarea"] > div,
            [data-testid="stChatInput"] [data-baseweb="textarea"] [role="textbox"] {
                background: transparent !important;
                border: 0;
                box-shadow: none;
            }
            [data-testid="stChatInput"] input,
            [data-testid="stChatInput"] div,
            [data-testid="stChatInput"] [data-baseweb="base-input"] {
                background: transparent !important;
                border-color: transparent !important;
                box-shadow: none !important;
            }
            [data-testid="stChatInput"] textarea:-webkit-autofill,
            [data-testid="stChatInput"] textarea:-webkit-autofill:hover,
            [data-testid="stChatInput"] textarea:-webkit-autofill:focus {
                -webkit-text-fill-color: #f8fafc !important;
                -webkit-box-shadow: 0 0 0 1000px #090b14 inset !important;
                caret-color: #a5b4fc;
                transition: background-color 9999s ease-out 0s;
            }
            [data-testid="stChatInput"] button {
                color: #c7d2fe;
                position: relative;
                z-index: 20;
            }
            [data-testid="stChatInput"] form {
                position: relative;
                z-index: 10;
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
                    width: 100%;
                    max-width: 100%;
                    padding-top: calc(1rem + env(safe-area-inset-top));
                    padding-right: 0.75rem;
                    padding-bottom: calc(8rem + env(safe-area-inset-bottom));
                    padding-left: 0.75rem;
                }
                .chat-header {
                    padding: 1rem;
                    border-radius: 18px;
                }
                .chat-header h1 {
                    font-size: clamp(1.55rem, 7vw, 2.1rem);
                    overflow-wrap: anywhere;
                }
                .chat-header p {
                    font-size: 0.92rem;
                }
                .chat-row {
                    width: 100%;
                }
                .chat-bubble {
                    max-width: 92%;
                    padding: 0.65rem 0.8rem;
                    font-size: 0.94rem;
                    overflow-wrap: anywhere;
                }
                [data-testid="stChatInput"] {
                    width: calc(100% - 1rem);
                    max-width: none;
                    left: 0.5rem;
                    right: 0.5rem;
                    bottom: 0.5rem;
                    margin: 0 auto;
                    border-radius: 18px;
                    background: rgba(9, 11, 20, 0.82) !important;
                }
                [data-testid="stBottom"],
                [data-testid="stBottomBlockContainer"],
                [data-testid="stChatFloatingInputContainer"],
                [data-testid="stChatInputContainer"] {
                    padding-bottom: env(safe-area-inset-bottom);
                    background: #090b14 !important;
                }
                [data-testid="stChatInput"] textarea {
                    max-width: 100%;
                    min-height: 44px;
                    background: transparent !important;
                }
                [data-testid="stSidebar"] {
                    width: min(82vw, 20rem);
                }
            }
            @media (max-width: 380px) {
                .chat-bubble {
                    max-width: 96%;
                    font-size: 0.9rem;
                }
                .chat-header {
                    padding: 0.85rem;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.html(
        """
        <script>
            (() => {
                const attachKeyboardDismiss = () => {
                    const container = document.querySelector(
                        '[data-testid="stChatInput"]'
                    );
                    if (!container) return;

                    const textarea = container.querySelector("textarea");
                    if (!textarea) return;

                    const dismissKeyboard = () => {
                        textarea.blur();
                        if (document.activeElement instanceof HTMLElement) {
                            document.activeElement.blur();
                        }
                    };

                    const form = container.querySelector("form");
                    if (form && !form.dataset.keyboardDismissBound) {
                        form.dataset.keyboardDismissBound = "true";
                        form.addEventListener("submit", dismissKeyboard, true);
                    }

                    container.querySelectorAll("button").forEach((button) => {
                        if (!button.dataset.keyboardDismissBound) {
                            button.dataset.keyboardDismissBound = "true";
                            button.addEventListener("pointerdown", dismissKeyboard, true);
                            button.addEventListener("click", dismissKeyboard, true);
                        }
                    });
                };

                attachKeyboardDismiss();
                new MutationObserver(attachKeyboardDismiss).observe(
                    document.body,
                    { childList: true, subtree: true }
                );
            })();
        </script>
        """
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

    st.html(
        """
        <script>
            setTimeout(() => {
                const container = document.querySelector(
                    '[data-testid="stChatInput"]'
                );
                const textarea = container
                    ? container.querySelector("textarea")
                    : document.activeElement;
                if (textarea && textarea.blur) {
                    textarea.blur();
                }
            }, 0);
        </script>
        """
    )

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
