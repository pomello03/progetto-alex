import pytest
import struct

@pytest.fixture
def fake_header_bytes():
    # 29 byte header per F1 25 UDP spec
    # Format: '<HBBBBBQfIIBB'
    # packetFormat (uint16) = 2025
    # gameYear (uint8) = 25
    # gameMajorVersion (uint8) = 1
    # gameMinorVersion (uint8) = 0
    # packetVersion (uint8) = 1
    # packetId (uint8) = 6 (telemetry)
    # sessionUID (uint64) = 123456789
    # sessionTime (float) = 100.5
    # frameIdentifier (uint32) = 1000
    # overallFrameIdentifier (uint32) = 1000
    # playerCarIndex (uint8) = 0
    # secondaryPlayerCarIndex (uint8) = 255
    
    return struct.pack(
        '<HBBBBBQfIIBB',
        2025, 25, 1, 0, 1, 6, 123456789, 100.5, 1000, 1000, 0, 255
    )
