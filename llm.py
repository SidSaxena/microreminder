import requests
import json

# LM Studio typically runs here:
LMSTUDIO_URL = "http://localhost:1234/v1/chat/completions"
MODEL = "qwen/qwen3-4b-2507"

def parse_reminder(user_input: str) -> dict:
    """
    Use local LLM (LM Studio) to extract reminder details.
    """
    prompt = f"""
    You are a reminder assistant. A user will speak casually and conversationally with or without filler words.
    Your job: extract the clean structured reminder.

    Return JSON with:
    - trigger: the condition/event (e.g. "buy PC parts", "meet Sam")
    - action: the task (e.g. "buy thermal paste", "give Sam the book")
    - category: one of [shopping, meeting, inspection, general]
    - tags: optional keywords

    User said (raw speech): "{user_input}"

    JSON:
    """
    
    response = requests.post(
        LMSTUDIO_URL,
        headers={"Content-Type": "application/json"},
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        },
    )

    content = response.json()["choices"][0]["message"]["content"]

    try:
        data = json.loads(content)
    except:
        raise ValueError(f"LLM returned invalid JSON: {content}")

    return data


def match_trigger(event: str, reminders: list) -> list:
    """
    Ask local LLM if the event matches any reminder triggers.
    Returns list of reminder IDs.
    """
    reminders_json = json.dumps([{
        "id": r.id,
        "trigger": r.trigger,
        "action": r.action,
        "category": r.category
    } for r in reminders])

    prompt = f"""
    You are a reminder assistant.
    Event: "{event}"

    Reminders: {reminders_json}

    Return a JSON array of reminder IDs that match this event.
    Example: [1, 3]
    """

    response = requests.post(
        LMSTUDIO_URL,
        headers={"Content-Type": "application/json"},
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        },
    )

    content = response.json()["choices"][0]["message"]["content"]

    try:
        ids = json.loads(content)
    except:
        raise ValueError(f"LLM returned invalid JSON: {content}")

    return ids