"""Gemini client using modern google-genai SDK."""
import asyncio
from dataclasses import dataclass
from typing import List, Optional
from google import genai
from google.genai.types import GenerateContentConfig
from config.prompts import SYSTEM_PROMPT
from config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class GeminiResponse:
    text: Optional[str] = None

    @property
    def is_function_call(self) -> bool:
        return False


class GeminiClient:
    def __init__(self):
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)

    async def generate_response(
        self,
        history: List[dict],
        user_message: str,
    ) -> GeminiResponse:
        def _run():
            try:
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        {"role": "user", "parts": [{"text": user_message}]}
                    ],
                    config=GenerateContentConfig(
                        temperature=0.7,
                        max_output_tokens=150,
                        system_instruction=SYSTEM_PROMPT.strip(),
                    ),
                )
                return GeminiResponse(text=response.text)
            except Exception as e:
                logger.error("Gemini error: %s", e)
                return GeminiResponse(
                    text="Sorry, I'm having trouble responding right now."
                )

        return await asyncio.to_thread(_run)