import asyncio
import struct
import structlog
from typing import Callable, Coroutine
from telemetry.header import parse_header, HEADER_SIZE

logger = structlog.get_logger()

class TelemetryHarvester(asyncio.DatagramProtocol):
    def __init__(self, dispatch_callback: Callable[[int, bytes, int], None]):
        self.dispatch = dispatch_callback
        self.packet_count = 0

    def connection_made(self, transport):
        self.transport = transport
        logger.info("udp_harvester_connected")

    def datagram_received(self, data, addr):
        self.packet_count += 1
        if self.packet_count % 100 == 0:
             logger.debug("packets_received", total=self.packet_count)

        if len(data) < HEADER_SIZE:
            logger.warning("packet_too_small", size=len(data))
            return
            
        try:
            header = parse_header(data)
            
            # DEBUG: Log the first few formats to be sure
            if self.packet_count <= 10 or self.packet_count % 500 == 0:
                logger.info("packet_info", format=header.m_packetFormat, id=header.m_packetId)

            # Only process if it's 2023, 2024 or 2025 format
            if header.m_packetFormat not in (2023, 2024, 2025):
                return
                
            player_index = header.m_playerCarIndex
            packet_id = header.m_packetId
            
            if packet_id in (6, 7, 10):
                self.dispatch(packet_id, data, player_index)
                
        except Exception as e:
            logger.error("parsing_error", error=str(e))
