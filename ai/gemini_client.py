import requests
from dotenv import load_dotenv
from config import Config

load_dotenv()

SYSTEM_PROMPT = f"""
You are Jarvis, an advanced AI desktop assistant.
You help {Config.USER_NAME}.
Keep responses concise and helpful.
"""

class GeminiClient:
    def __init__(self):
        self.api_key = getattr(Config, "OPENROUTER_API_KEY", "")

        if not self.api_key:
            print("[Jarvis] No OpenRouter API key found.")
            self._ready = False
            return

        self._ready = True
        print("[Jarvis] OpenRouter Ready.")

    def chat(self, user_message, history=None):

        if not self._ready:
            return "OpenRouter API key missing."

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        for msg in (history or []):
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        messages.append({
            "role": "user",
            "content": user_message
        })

        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "openai/gpt-4o-mini",
                    "messages": messages
                },
                timeout=30
            )

            data = response.json()

            return data["choices"][0]["message"]["content"]

        except Exception as e:
            print("[OpenRouter Error]", e)
            return "Sorry, I couldn't contact my AI backend."