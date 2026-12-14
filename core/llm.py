import os

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")


def generate(prompt: str) -> str:
    """Send a prompt to the LLM and return the text. Never crashes the app."""
    key = os.getenv("LLM_API_KEY")
    if not key:
        return "⚠️ No API key found. Add LLM_API_KEY to your .env file."
    try:
        from google import genai

        client = genai.Client(api_key=key)
        resp = client.models.generate_content(model=MODEL, contents=prompt)
        return resp.text or "(The AI returned an empty response.)"
    except Exception as e:
        return f"⚠️ AI request failed: {e}"