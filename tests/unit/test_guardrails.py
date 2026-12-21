from src.guardrails import (
    build_profile_system_prompt,
)


def test_profile_name_is_in_system_prompt():
    prompt = build_profile_system_prompt("Arib Alimuddin Patel")
    assert "Arib Alimuddin Patel" in prompt
