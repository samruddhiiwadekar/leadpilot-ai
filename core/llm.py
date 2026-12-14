import os
import time

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
# Optional backups, comma separated, used if the main model keeps failing
FALLBACKS = [m.strip() for m in os.getenv("LLM_FALLBACK_MODELS", "").split(",") if m.strip()]

RETRYABLE = ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "500", "INTERNAL")


def generate(prompt: str) -> str:
    """Send a prompt to the LLM and return the text. Retries on busy servers and never crashes the app."""
    key = os.getenv("LLM_API_KEY")
    if not key:
        return "⚠️ No API key found. Add LLM_API_KEY to your .env file."

    try:
        from google import genai
        client = genai.Client(api_key=key)
    except Exception as e:
        return f"⚠️ Could not start the AI client: {e}"

    last_error = ""
    for model in [MODEL] + FALLBACKS:
        for attempt in range(4):
            try:
                resp = client.models.generate_content(model=model, contents=prompt)
                return resp.text or "(The AI returned an empty response.)"
            except Exception as e:
                last_error = str(e)
                if any(code in last_error for code in RETRYABLE):
                    time.sleep(2 * (attempt + 1))   # wait 2s, 4s, 6s, 8s
                    continue
                break  # a non-temporary error (bad key, bad model name): try the next model
    return ("⚠️ The AI service is busy right now. Please wait a minute and try again.\n\n"
            f"Details: {last_error}")