import os
import requests
from dotenv import load_dotenv

load_dotenv()

EURIAI_API_KEY = os.getenv("EURIAI_API_KEY")
EURIAI_URL = "https://api.euron.one/api/v1/euri/chat/completions"


def euriai_chat(messages, model="gpt-4o-mini", temperature=0.7):
    if not EURIAI_API_KEY:
        return "Error: EURIAI_API_KEY not set"

    try:
        headers = {
            "Authorization": f"Bearer {EURIAI_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 1500  # ✅ Increased from 500 to 1500 for longer responses
        }

        response = requests.post(
            EURIAI_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

        if response.status_code != 200:
            return f"API Error: {response.text}"

        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    except Exception as e:
        return f"Request failed: {str(e)}"
