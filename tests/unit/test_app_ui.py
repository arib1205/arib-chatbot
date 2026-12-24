from unittest.mock import MagicMock, patch

from src.app_ui import (
    configure_page,
    render_keyboard_dismissal_helper,
    render_landing_page,
    render_chat_styles,
    render_sidebar,
    render_thinking_indicator,
)


def test_page_config_expands_sidebar():
    with patch("src.app_ui.st") as streamlit:
        configure_page()

    assert streamlit.set_page_config.call_args.kwargs["initial_sidebar_state"] == "expanded"


def test_page_config_hides_sidebar_outside_development():
    with patch("src.app_ui.is_development_mode", return_value=False):
        with patch("src.app_ui.st") as streamlit:
            configure_page()

    markup = "\n".join(
        call.args[0]
        for call in streamlit.markdown.call_args_list
        if call.args
    )
    assert '[data-testid="stSidebar"]' in markup
    assert "visibility: hidden" in markup


def test_render_thinking_indicator_shows_three_animated_dots():
    placeholder = MagicMock()

    render_thinking_indicator(placeholder)

    placeholder.markdown.assert_called_once()
    markup = placeholder.markdown.call_args.args[0]
    assert 'class="thinking-dots"' in markup
    assert markup.count("<span>") == 3
    assert 'role="status"' in markup


def test_landing_page_mobile_layout_has_no_vertical_scroll():
    with patch("src.app_ui.st") as streamlit:
        streamlit.columns.return_value = [
            MagicMock(),
            MagicMock(),
            MagicMock(),
        ]
        render_landing_page()

    markup = "\n".join(
        call.args[0]
        for call in streamlit.markdown.call_args_list
        if call.args
    )
    assert "height: 100dvh" in markup
    assert "overflow: hidden" in markup
    assert 'data-testid="stMainBlockContainer"' in markup
    assert 'data-testid="stAppScrollToBottomContainer"' in markup
    assert 'data-testid="stBottomBlockContainer"' in markup
    assert ".st-emotion-cache-1tfdfrn" in markup


def test_chat_mobile_input_uses_16px_font():
    with patch("src.app_ui.st") as streamlit:
        render_chat_styles()

    markup = "\n".join(
        call.args[0]
        for call in streamlit.markdown.call_args_list
        if call.args
    )
    assert '[data-testid="stChatInput"] textarea' in markup
    assert "font-size: 16px !important" in markup
    assert "-webkit-text-size-adjust: 100%" in markup


def test_chat_loading_indicator_has_delayed_reveal():
    with patch("src.app_ui.st") as streamlit:
        streamlit.columns.return_value = [
            MagicMock(),
            MagicMock(),
            MagicMock(),
        ]
        render_landing_page()

    markup = "\n".join(
        call.args[0]
        for call in streamlit.markdown.call_args_list
        if call.args
    )
    assert ".welcome-loading" in markup
    assert "800ms forwards" in markup


def test_sidebar_is_hidden_outside_development():
    with patch("src.app_ui.os.getenv", return_value=""):
        with patch("src.app_ui.st") as streamlit:
            render_sidebar()
            render_chat_styles()

    streamlit.sidebar.__enter__.assert_not_called()
    markup = "\n".join(
        call.args[0]
        for call in streamlit.markdown.call_args_list
        if call.args
    )
    assert '[data-testid="stSidebar"]' in markup
    assert "display: none !important" in markup


def test_keyboard_dismissal_helper_blurs_chat_textarea_on_submit():
    with patch("src.app_ui.st") as streamlit:
        render_keyboard_dismissal_helper()

    streamlit.html.assert_called_once()
    markup = streamlit.html.call_args.args[0]
    assert streamlit.html.call_args.kwargs["unsafe_allow_javascript"] is True
    assert 'chatInput.blur()' in markup
    assert '["click", "keydown"]' in markup
    assert 'window.setTimeout(blurActiveChatInput, 200)' in markup
    assert 'pointerdown' not in markup
    assert 'touchstart' not in markup
    assert '[data-testid="stChatInput"] button' in markup
