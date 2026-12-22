from unittest.mock import MagicMock, patch

from src.app_ui import render_chat_styles, render_thinking_indicator


def test_render_thinking_indicator_shows_three_animated_dots():
    placeholder = MagicMock()

    render_thinking_indicator(placeholder)

    placeholder.markdown.assert_called_once()
    markup = placeholder.markdown.call_args.args[0]
    assert 'class="thinking-dots"' in markup
    assert markup.count("<span>") == 3
    assert 'role="status"' in markup


def test_render_chat_styles_add_mobile_responsive_layout():
    with patch("src.app_ui.st.markdown") as markdown:
        render_chat_styles()

    markup = markdown.call_args.args[0]
    assert "@media (max-width: 640px)" in markup
    assert "width: 100%" in markup
    assert "100dvh" in markup
    assert "env(safe-area-inset-bottom)" in markup


def test_render_chat_styles_uses_dark_chat_input():
    with patch("src.app_ui.st.markdown") as markdown:
        render_chat_styles()

    markup = markdown.call_args.args[0]
    assert "[data-testid=\"stChatInput\"] textarea" in markup
    assert "background: rgba(9, 11, 20, 0.82) !important" in markup
    assert "backdrop-filter: blur(18px)" in markup
    assert "background: transparent !important" in markup
    assert "color: #f8fafc !important" in markup
    assert "-webkit-text-fill-color: #f8fafc" in markup


def test_render_chat_styles_hides_streamlit_footer_and_darkens_bottom():
    with patch("src.app_ui.st.markdown") as markdown:
        render_chat_styles()

    markup = markdown.call_args.args[0]
    assert "[data-testid=\"stFooter\"]" in markup
    assert "[data-testid=\"stAppDeployButton\"]" in markup
    assert "[data-testid=\"stBottom\"]" in markup
    assert "background: #090b14 !important" in markup
    assert "-webkit-autofill" in markup
