from unittest.mock import MagicMock

from src.app_ui import render_thinking_indicator


def test_render_thinking_indicator_shows_three_animated_dots():
    placeholder = MagicMock()

    render_thinking_indicator(placeholder)

    placeholder.markdown.assert_called_once()
    markup = placeholder.markdown.call_args.args[0]
    assert 'class="thinking-dots"' in markup
    assert markup.count("<span>") == 3
    assert 'role="status"' in markup
