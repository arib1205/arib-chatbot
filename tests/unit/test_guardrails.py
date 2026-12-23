from datetime import datetime, timedelta, timezone

from src.guardrails import build_profile_system_prompt, check_usage


def test_profile_name_is_in_system_prompt():
    prompt = build_profile_system_prompt("Arib Alimuddin Patel")
    assert "Arib Alimuddin Patel" in prompt


def test_listed_skill_prompts_require_specific_profile_evidence():
    prompt = build_profile_system_prompt("Arib Alimuddin Patel")
    assert "specific project or role" in prompt
    assert "If the profile gives no example" in prompt


def test_unlisted_skill_prompts_emphasize_fast_learning_and_adaptability():
    prompt = build_profile_system_prompt("Arib Alimuddin Patel")
    assert "fast learner" in prompt
    assert "adapts to new languages" in prompt
    assert "and skills" in prompt


def test_input_length_is_rejected():
    state = {}
    response = check_usage(state, "x" * 501, max_input_length=500)
    assert "500 characters" in response
    assert "daily_question_count" not in state


def test_minute_limit_is_rejected():
    state = {}
    now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)

    for minute in range(5):
        assert check_usage(state, "Question", now=now) is None

    response = check_usage(state, "One more", now=now)
    assert "pause for a minute" in response


def test_daily_limit_is_rejected_and_resets_next_day():
    state = {}
    now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)

    for minute in range(20):
        response = check_usage(
            state,
            "Question",
            now=now - timedelta(seconds=minute),
            minute_limit=100,
        )
        assert response is None

    response = check_usage(
        state,
        "One more",
        now=now,
        minute_limit=100,
    )
    assert "today’s 20-question limit" in response

    response = check_usage(
        state,
        "Next day",
        now=now + timedelta(days=1),
        minute_limit=100,
    )
    assert response is None
