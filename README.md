# Progetto ALEX - Virtual Race Engineer 🏎️🤖

> **An AI-powered, real-time Virtual Race Engineer that bridges high-frequency telemetry data with strategic voice coaching for F1 simulators.**

---

## 📋 Table of Contents
1. [Overview](#-overview)
2. [Key Features](#-key-features)
3. [Architecture & Workflow](#-architecture--workflow)
4. [Technical Stack](#-technical-stack)
5. [Getting Started](#-getting-started)
   - [Environment Setup](#1-environment-setup)
   - [Configuration](#2-configuration)
   - [Execution](#3-execution)
6. [Future Enhancements](#-future-enhancements)

---

## 🧠 Overview

**Progetto ALEX** is a state-of-the-art virtual race engineer designed to work interactively with F1 racing simulators. By processing raw UDP telemetry packets sent directly from the game, the system acts as a high-performance bridge. It aggregates, filters, and analyzes vehicle parameters (tyre temperatures, wing damage, fuel levels, track grip), translating them into strategic recommendations. 

Through **Large Language Models (Groq)** and a **completely hands-free voice interface (Speech-to-Text and Text-to-Speech)**, the driver receives real-time, low-latency pit-wall coaching while maintaining 100% focus on the track.

---

## ✨ Key Features

*   **UDP Telemetry Harvesting**: Low-level parsing of high-frequency UDP packets (default port `20777`) conforming to the official F1 24/25 telemetry specifications.
*   **Context-Aware Strategy (Llama 3.3 70B)**: Real-time strategic advice powered by **Groq**, utilizing specialized system prompts configured to think like an elite Formula 1 strategist.
*   **Hands-Free Voice Interface**: 
    *   **Vosk STT**: Offline, low-overhead speech recognition to trigger engineer status reports via voice commands.
    *   **Edge-TTS**: Premium, natural-sounding Text-to-Speech synthesis for clear radio communication.
*   **Delta-Filtering Engine**: Specialized delta thresholds which flag "dirty state changes". This ensures the AI is only invoked when crucial car state variations occur (e.g. sudden wing damage, tire overheat, critical fuel levels), avoiding API bloat and ensuring ultra-low latency.
*   **Real-time Dashboard visualizer**: A reactive, modern Next.js dashboard demonstrating running state parameters, speed, RPM, battery levels, and engineer transcriptions.

---

## 🏗️ Architecture & Workflow

The architecture is highly decoupled to isolate network networking, AI reasoning, speech threads, and UI visualizations:

```mermaid
graph TD
    F1[F1 Game Telemetry UDP] -->|Port 20777| Harvester[Telemetry Harvester]
    Harvester -->|Binary Parsing| Aggregator[State Aggregator]
    
    Driver([Driver Voice Command]) -->|Offline STT| Vosk[Vosk Engine]
    Vosk -->|Text Intent| Orchestrator[Central Orchestrator]
    
    Aggregator -->|Delta Filtering / Clean State| Orchestrator
    
    Orchestrator -->|State Payload| Groq[Groq Llama 3.3 70B]
    Groq -->|Strategy Text| EdgeTTS[Edge-TTS Engine]
    EdgeTTS -->|Audio Radio Feed| Driver
    
    Orchestrator -->|WebSockets| Dashboard[Next.js Web Dashboard]
```

### Module Breakdown:
*   **`main.py`**: The central coordinator initialization script, hosting the event loop, UDP listeners, and a FastAPI server mapping WebSocket channels.
*   **`ai/`**:
    *   `engineer_client.py`: Manages stateful chat sessions with Groq, utilizing optimized custom prompts.
    *   `aggregator.py`: Tracks rolling telemetry values, running delta-filtering logic to raise dirty flags for strategic events.
*   **`telemetry/`**:
    *   `harvester.py`: Dedicated UDP socket listener.
    *   `packets.py`: Complete binary parsing implementation for the F1 24/25 UDP packet structure.
*   **`dashboard/`**:
    *   Vibrant Next.js frontend visualizer displaying telemetry data, lap records, and radio logs in a cyber-neon dashboard grid.

---

## 🛠️ Technical Stack

*   **Core Logic**: Python 3.12+
*   **AI Model**: `llama-3.3-70b-versatile` (via Groq Cloud SDK)
*   **Web Server**: FastAPI + WebSockets
*   **Voice Suite**:
    *   `vosk` (Offline local models)
    *   `edge-tts` (High-fidelity online Microsoft Edge speech API)
    *   `pygame` (Audio playback engine)
*   **Observability**: `structlog` for high-throughput async structured logging.
*   **UI/Frontend**: React, Next.js, CSS custom grids.

---

## 🚀 Getting Started

### 1. Environment Setup
Clone the repository, create a virtual environment, and install dependencies:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configuration
Copy the environment template and insert your API key:
```powershell
cp .env.example .env
```
Fill out the variables inside `.env`:
```ini
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Execution
Launch the full pipeline (UDP Server + FastAPI WebSocket + Dashboard dev server):
```powershell
powershell .\start.ps1
```
Open your browser to `http://localhost:3000` to view the running telemetry dashboard. Configure your F1 game telemetry settings to output UDP packets to `127.0.0.1` on port `20777`.

---

## 🔮 Future Enhancements
- [ ] Integration of offline Local LLMs (via Ollama) to allow zero-latency, offline strategically offline sessions.
- [ ] Support for additional sim racing protocols (Assetto Corsa Competizione, iRacing).
- [ ] Detailed post-race AI telemetry analysis with structured CSV reports.
