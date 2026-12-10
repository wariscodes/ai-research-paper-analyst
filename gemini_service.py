
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def get_api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


def get_client() -> genai.Client:
    api_key = get_api_key()

    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "Gemini API key nahi mili. .env file mein GEMINI_API_KEY set karo."
        )

    return genai.Client(api_key=api_key)


def call_gemini(prompt: str, json_output: bool = False) -> str:
    client = get_client()

    config: Any = None

    if json_output:
        config = types.GenerateContentConfig(
            response_mime_type="application/json"
        )

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=config,
    )

    answer = response.text

    if not answer:
        raise RuntimeError("Gemini ne empty response diya. Dobara try karo.")

    return answer.strip()
