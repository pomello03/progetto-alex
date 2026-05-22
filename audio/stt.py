import asyncio
import json
import sounddevice as sd
from vosk import Model, KaldiRecognizer
from config import VOSK_MODEL_PATH
import structlog

logger = structlog.get_logger()

class VoiceListener:
    def __init__(self, callback):
        self.callback = callback
        try:
            self.model = Model(VOSK_MODEL_PATH)
            self.recognizer = KaldiRecognizer(self.model, 16000)
        except Exception as e:
            logger.error("vosk_model_load_failed", error=str(e))
            self.model = None

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            logger.warning("audio_status", status=status)
        if self.recognizer.AcceptWaveform(bytes(indata)):
            result = json.loads(self.recognizer.Result())
            text = result.get('text', '')
            if 'engineer' in text.lower() or 'ingegnere' in text.lower():
                logger.info("wake_word_detected", text=text)
                # Pass the question to the async callback
                # We use asyncio.run_coroutine_threadsafe to jump back to main loop
                loop = asyncio.get_event_loop()
                asyncio.run_coroutine_threadsafe(self.callback(text), loop)

    async def listen(self):
        if not self.model:
            logger.warning("stt_disabled_no_model")
            return
            
        logger.info("stt_listening")
        # Run blocking sounddevice stream in an executor or just use stream context
        # Since sounddevice Stream with callback is non-blocking to the main thread
        # we can just keep it open.
        with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                               channels=1, callback=self._audio_callback):
            while True:
                await asyncio.sleep(1)
