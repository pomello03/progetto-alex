import asyncio
import time
import structlog
from config import UDP_HOST, UDP_PORT, AI_COOLDOWN_S
from telemetry.harvester import TelemetryHarvester
from telemetry.packets import parse_car_telemetry, parse_car_status, parse_car_damage
from telemetry.delta_filter import DeltaFilter
from ai.aggregator import ContextAggregator
from ai.engineer_client import RaceEngineer
from audio.tts import VoiceSynth
from audio.stt import VoiceListener
import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import json

logger = structlog.get_logger()

global_orchestrator = None

# --- Web Server Setup ---
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

connected_clients = set()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.add(websocket)
    try:
        while True:
            text = await websocket.receive_text()
            try:
                data = json.loads(text)
                if data.get("type") == "chat" and data.get("message"):
                    logger.info("web_chat_received", message=data["message"])
                    if global_orchestrator:
                        loop = asyncio.get_event_loop()
                        loop.create_task(global_orchestrator.handle_voice_query(data["message"]))
            except Exception:
                pass
    except Exception:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

async def broadcast_ws(message: str):
    if not connected_clients:
        return
    logger.debug("broadcasting_to_clients", count=len(connected_clients))
    for client in list(connected_clients):
        try:
            await client.send_text(message)
        except Exception as e:
            logger.warning("broadcast_failed", error=str(e))
            if client in connected_clients:
                connected_clients.remove(client)

# ------------------------

class Orchestrator:
    def __init__(self):
        self.delta_filter = DeltaFilter()
        self.aggregator = ContextAggregator()
        self.ai = RaceEngineer()
        self.tts = VoiceSynth()
        self.stt = VoiceListener(self.handle_voice_query)
        self.last_ai_time = 0
        self.packet_stats = {"total": 0, "dispatched": 0}

    def handle_packet(self, packet_id: int, data: bytes, player_index: int):
        self.packet_stats["total"] += 1
        deltas = {}
        try:
            if packet_id == 6:
                tel = parse_car_telemetry(data, player_index)
                deltas = self.delta_filter.filter_telemetry(tel)
            elif packet_id == 7:
                stat = parse_car_status(data, player_index)
                deltas = self.delta_filter.filter_status(stat)
            elif packet_id == 10:
                dam = parse_car_damage(data, player_index)
                deltas = self.delta_filter.filter_damage(dam)
        except Exception as e:
            logger.error("parsing_error_in_orchestrator", packet_id=packet_id, error=str(e))

        if deltas:
            self.packet_stats["dispatched"] += 1
            self.aggregator.update(deltas)
        
        # Broadcast every 10th packet to ensure dashboard stays in sync even with small changes
        # or every time we have a significant delta
        if (deltas or self.packet_stats["total"] % 10 == 0) and connected_clients:
            state_json = json.dumps(self.aggregator.state)
            loop = asyncio.get_event_loop()
            loop.create_task(broadcast_ws(state_json))
            
        if self.packet_stats["total"] % 500 == 0:
            logger.info("orchestrator_stats", stats=self.packet_stats, current_state=self.aggregator.state)

    async def handle_voice_query(self, text: str):
        # Voice queries bypass the cooldown as they are explicit requests
        snapshot = self.aggregator.emit_snapshot()
        logger.info("voice_query_received", text=text)
        response = await self.ai.ask_engineer(snapshot, user_question=text)
        if response:
            await self.tts.speak(response)
            if connected_clients:
                loop = asyncio.get_event_loop()
                loop.create_task(broadcast_ws(json.dumps({"type": "ai_response", "text": response})))

    async def ai_loop(self):
        while True:
            # We poll frequently but only emit if aggregator says so
            await asyncio.sleep(0.5) 
            
            # Check if we should emit based on aggregator state AND cooldown
            now = time.time()
            if self.aggregator.should_emit() and (now - self.last_ai_time) >= AI_COOLDOWN_S:
                snapshot = self.aggregator.emit_snapshot()
                logger.info("requesting_ai_automated", snapshot=snapshot)
                
                response = await self.ai.ask_engineer(snapshot)
                logger.info("ai_response", response=response)
                
                if response and response.lower().strip(".") not in ["steady", "waiting for data"]:
                    self.last_ai_time = time.time()
                    await self.tts.speak(response)
                    if connected_clients:
                        loop = asyncio.get_event_loop()
                        loop.create_task(broadcast_ws(json.dumps({"type": "ai_response", "text": response})))

async def main():
    global global_orchestrator
    logger.info("starting_virtual_race_engineer")
    
    orchestrator = Orchestrator()
    global_orchestrator = orchestrator
    
    loop = asyncio.get_running_loop()
    transport, protocol = await loop.create_datagram_endpoint(
        lambda: TelemetryHarvester(orchestrator.handle_packet),
        local_addr=(UDP_HOST, UDP_PORT)
    )
    
    logger.info("udp_listening", port=UDP_PORT)
    
    # Configure Uvicorn to run within our event loop
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, loop="asyncio", log_level="warning")
    server = uvicorn.Server(config)
    
    try:
        await asyncio.gather(
            orchestrator.ai_loop(),
            orchestrator.stt.listen(),
            server.serve()
        )
    except asyncio.CancelledError:
        pass
    finally:
        transport.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("shutting_down")
