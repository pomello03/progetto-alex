import os
import asyncio
import structlog
from groq import AsyncGroq
from ai.prompts import SYSTEM_PROMPT
from config import AI_MODEL, AI_MAX_TOKENS, AI_TEMPERATURE

logger = structlog.get_logger()

class RaceEngineer:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY non configurata in .env")
        
        self.client = AsyncGroq(api_key=api_key)
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        
    async def ask_engineer(self, context_json: str, user_question: str = None) -> str:
        """
        Calls the Groq API for ultra-low latency responses.
        """
        input_text = f"Telemetry: {context_json}"
        if user_question:
            input_text = f"QUESTION: {user_question}\nCURRENT_STATE: {context_json}"

        # Maintain a short local history for context (Groq doesn't have server-side state like Interactions API)
        self.history.append({"role": "user", "content": input_text})
        
        # Keep history manageable (System + last 5 turns)
        if len(self.history) > 11:
            self.history = [self.history[0]] + self.history[-10:]

        try:
            completion = await self.client.chat.completions.create(
                model=AI_MODEL,
                messages=self.history,
                max_tokens=AI_MAX_TOKENS,
                temperature=AI_TEMPERATURE,
            )
            
            response = completion.choices[0].message.content
            self.history.append({"role": "assistant", "content": response})
            return response
            
        except Exception as e:
            logger.error("groq_inference_failed", error=str(e))
            return f"Comms error: {str(e)}"
