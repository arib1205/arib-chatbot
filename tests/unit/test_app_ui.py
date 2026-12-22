from unittest.mock import MagicMock, patch

from src.app_ui import render_landing_page, render_thinking_indicator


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
