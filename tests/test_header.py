import pytest
import ctypes
from telemetry.header import PacketHeader, parse_header, HEADER_SIZE

def test_header_size_is_29_bytes():
    assert ctypes.sizeof(PacketHeader) == HEADER_SIZE
    assert HEADER_SIZE == 29

def test_parse_header_packet_id(fake_header_bytes):
    header = parse_header(fake_header_bytes)
    assert header.m_packetId == 6

def test_parse_header_session_time(fake_header_bytes):
    header = parse_header(fake_header_bytes)
    assert abs(header.m_sessionTime - 100.5) < 0.001

def test_parse_header_player_car_index(fake_header_bytes):
    header = parse_header(fake_header_bytes)
    assert header.m_playerCarIndex == 0

def test_parse_header_rejects_short_buffer():
    short_buffer = b'\x00' * 28
    with pytest.raises(ValueError):
        parse_header(short_buffer)
