import os
import asyncio
import structlog
from google import genai
from google.genai import types
from ai.prompts import SYSTEM_PROMPT
from config import GEMINI_MODEL, GEMINI_MAX_TOKENS, GEMINI_TEMPERATURE

logger = structlog.get_logger()

class GeminiEngineer:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY non configurata in .env")
        
        # Initialize google-genai client
        self.client = genai.Client(api_key=api_key)
        self.last_interaction_id = None
        
    async def ask_engineer(self, context_json: str, user_question: str = None) -> str:
        """
        Calls the Gemini Interactions API.
        If user_question is provided, it's a pilot query.
        Otherwise, it's an automated telemetry update.
        """
        # We use a combined input: current context + optional question
        input_text = f"Telemetry: {context_json}"
        if user_question:
            input_text = f"QUESTION: {user_question}\nCURRENT_STATE: {context_json}"

        try:
            response = await self.client.aio.models.generate_content(
                model=GEMINI_MODEL,
                contents=input_text,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    max_output_tokens=GEMINI_MAX_TOKENS,
                    temperature=GEMINI_TEMPERATURE,
                )
            )
            return response.text
            
        except Exception as e:
            logger.error("gemini_interaction_failed", error=str(e))
            return f"Comms error: {str(e)}"
