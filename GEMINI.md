# GEMINI.md - Progetto ALEX

## Project Overview
**Progetto ALEX** is a real-time **Virtual Race Engineer** designed for F1 racing simulators. The system acts as a high-performance bridge between raw car data and actionable AI-driven strategy.

### Core Objectives
- **Data Ingestion**: High-frequency UDP packet processing (Port 20777).
- **Intelligence**: Context-aware analysis using **Groq (Llama 3.3 70B)** to provide ultra-low latency pit-wall advice.
- **Interaction**: Hands-free operation via **Speech-to-Text (Vosk)** and **Text-to-Speech (Edge-TTS)**.
- **Efficiency**: Delta-filtering logic to ensure AI is only invoked when significant car state changes occur.

## Architecture
- `main.py`: The central `Orchestrator` managing the event loop, UDP server, and component coordination. Features a **reactive AI loop** and a **FastAPI/WebSocket server** on port 8000.
- `ai/`:
    - `engineer_client.py`: Interface with **Groq** for high-speed, stateful conversations.
    - `aggregator.py`: Manages the rolling state. Uses a **dirty flag** to ensure AI is only called when new significant data arrives.
- `telemetry/`:
    - `harvester.py`: Low-level UDP listener.
    - `packets.py`: Binary parsing of **F1 24/25 protocol** structures.
- `dashboard/`: A Next.js based web dashboard served on port 3000.

## Technical Stack
- **AI Model**: `llama-3.3-70b-versatile` (via Groq).
- **Libraries**: `groq`, `fastapi`, `vosk`, `edge-tts`, `structlog`, `pygame`.

## Building and Running
1. **Environment**: `pip install -r requirements.txt`.
2. **Configuration**: Set `GROQ_API_KEY` in `.env`.
3. **Execution**: `powershell .\start.ps1`.
