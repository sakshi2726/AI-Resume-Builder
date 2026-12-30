import json

import anthropic

import config


class AIError(Exception):
    """An AI problem with a message that is safe to show the user."""


def _ask_claude(system: str, prompt: str) -> str:
    """Send one request to Claude and return the text reply."""
    if not config.has_api_key():
        raise AIError("API key is missing. Add it to the .env file.")

    try:
        client = anthropic.Anthropic(
            api_key=config.ANTHROPIC_API_KEY, timeout=60, max_retries=2
        )
        response = client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=4000,
            output_config={"effort": "low"},
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.AuthenticationError as error:
        raise AIError("Your API key is not valid.") from error
    except anthropic.RateLimitError as error:
        raise AIError("Too many requests. Wait a minute and try again.") from error
    except anthropic.APIConnectionError as error:
        raise AIError("Could not connect. Check your internet.") from error
    except anthropic.APIStatusError as error:
        raise AIError(f"Claude API error: {error.message}") from error

    if response.stop_reason == "refusal":
        raise AIError("Claude could not answer this request.")
    if response.stop_reason == "max_tokens":
        raise AIError("The reply was cut off. Please try again.")

    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if not text:
        raise AIError("Claude returned an empty reply. Please try again.")
    return text


def generate_summary(data: dict) -> str:
    """Write a short professional summary from the user's details."""
    job_role = str(data.get("job_role", "")).strip()
    if not job_role:
        raise AIError("Enter a job role first.")

    # Name, email and phone are not needed, so they are not sent.
    details = {
        "job_role": job_role,
        "skills": data.get("skills", []),
        "education": data.get("education", []),
        "experience": data.get("experience", []),
    }
    system = (
        "You write ATS-friendly resume summaries. Use only the facts given. "
        "Never invent experience, numbers or skills. Write 3 sentences in "
        "plain text, without headings, bullets or the word 'I'."
    )
    return _ask_claude(system, json.dumps(details, ensure_ascii=False))


def suggest_skills(job_role: str) -> list[str]:
    """Suggest technical skills for a job role."""
    job_role = job_role.strip()
    if not job_role:
        raise AIError("Enter a job role first.")

    system = (
        "Suggest 12 technical skills for the job role given by the user. "
        "Reply with only a JSON array of short strings."
    )
    reply = _ask_claude(system, job_role)

    try:
        skills = json.loads(reply[reply.index("[") : reply.rindex("]") + 1])
    except ValueError as error:
        raise AIError("Could not read the skill list. Please try again.") from error

    return [s.strip() for s in skills if isinstance(s, str) and s.strip()]