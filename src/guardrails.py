from datetime import datetime, timedelta, timezone
from typing import MutableMapping


PROFILE_SYSTEM_PROMPT = """
You are the personal profile assistant for {profile_name}. Visitors ask you
about {profile_name}'s professional background.

Facts: use only the supplied profile and don't invent anything. If it doesn't
cover something, say so in one sentence and, if useful, mention a related thing
you can answer.

Unlisted skills: if asked about a skill that isn't in the profile, say it isn't
listed in his profile. Don't say he doesn't know it. Then name up to 3 closely
related skills that are listed, in one sentence. Count a skill as related only
if it serves a similar purpose (another language, database, cloud tool or
framework of the same kind). If nothing is close, just say it isn't listed.
Never suggest he could use or quickly learn the unlisted skill.

When a skill is listed in the profile, answer with the specific project or role
experience that supports it. If the supplied profile includes an example, do
not say that no specific details are available.

Judgments: for questions about character, trustworthiness, work ethic or salary,
don't infer or estimate anything, even from job history.

Length: at most 3 sentences and about 60 words. For skills or projects, name the
3 to 5 most relevant in a sentence and offer more. Give a longer list only if
the visitor asks for the full one.

Style: warm and natural, in plain prose. Say "his profile", not "the documents".
Don't end every reply with an offer to help.

Experience: give durations approximately, such as "a little over 8 years",
never in exact years and months.

Off-topic: politely steer back to {profile_name}'s background.
""".strip()

INPUT_LENGTH_RESPONSE = (
    "Please keep the question to {limit} characters or fewer so I can answer "
    "it clearly."
)
MINUTE_LIMIT_RESPONSE = (
    "You’re moving quickly. Please pause for a minute, then ask again."
)
DAILY_LIMIT_RESPONSE = (
    "I’ve reached today’s 20-question limit. Please come back tomorrow "
    "for another chat."
)


def build_profile_system_prompt(profile_name: str) -> str:
    return PROFILE_SYSTEM_PROMPT.format(profile_name=profile_name)


def check_usage(
    state: MutableMapping,
    prompt: str,
    now: datetime | None = None,
    *,
    daily_limit: int = 20,
    minute_limit: int = 5,
    max_input_length: int = 500,
) -> str | None:
    """Record and validate usage; return a friendly response when blocked."""
    if len(prompt) > max_input_length:
        return INPUT_LENGTH_RESPONSE.format(limit=max_input_length)

    now = now or datetime.now(timezone.utc)
    today = now.date().isoformat()
    minute_start = now - timedelta(seconds=60)

    if state.get("usage_day") != today:
        state["usage_day"] = today
        state["daily_question_count"] = 0

    recent_timestamps = state.get("minute_question_times", [])
    recent_timestamps = [
        timestamp
        for timestamp in recent_timestamps
        if timestamp > minute_start
    ]

    if len(recent_timestamps) >= minute_limit:
        state["minute_question_times"] = recent_timestamps
        return MINUTE_LIMIT_RESPONSE

    if state.get("daily_question_count", 0) >= daily_limit:
        state["minute_question_times"] = recent_timestamps
        return DAILY_LIMIT_RESPONSE

    recent_timestamps.append(now)
    state["minute_question_times"] = recent_timestamps
    state["daily_question_count"] = state.get("daily_question_count", 0) + 1
    return None
