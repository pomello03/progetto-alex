import edge_tts
import pygame
import asyncio
import os
import tempfile
from config import TTS_VOICE

class VoiceSynth:
    def __init__(self):
        pygame.mixer.init()

    async def speak(self, text: str):
        if not text or text.strip() == "":
            return
            
        communicate = edge_tts.Communicate(text, TTS_VOICE)
        
        # We need a temp file since pygame needs to load it
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            temp_path = fp.name
            
        try:
            await communicate.save(temp_path)
            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
                
            pygame.mixer.music.unload()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
