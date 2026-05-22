import os
from dotenv import load_dotenv

load_dotenv()

# UDP Configuration
UDP_HOST = "0.0.0.0"
UDP_PORT = 20777

# AI Configuration (Groq)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
AI_MODEL = "llama-3.3-70b-versatile" 
AI_MAX_TOKENS = 50
AI_TEMPERATURE = 0.2
AI_COOLDOWN_S = 3.0

# Telemetry Configuration
SNAPSHOT_INTERVAL_S = 5.0

# Audio Configuration
TTS_VOICE = "it-IT-GiuseppeNeural"
VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"

# Delta Filter Thresholds
DELTA_THRESHOLDS = {
    "speed": 5,        # km/h
    "tyre_temp": 3,    # Celsius
    "fuel": 0.1,       # kg
    "tyre_wear": 2.0,  # percentage
    "damage": 1,       # percentage
    "throttle": 0.05,  # 5%
    "brake": 0.05,     # 5%
    "engine_rpm": 200, # RPM
    "ers": 50000.0,    # Joules
}
