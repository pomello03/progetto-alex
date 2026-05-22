import struct
import pytest
from telemetry.packets import parse_car_telemetry, parse_car_status, CAR_TELEMETRY_SIZE, CAR_STATUS_SIZE
from telemetry.header import HEADER_SIZE

def test_parse_car_telemetry():
    # Build a fake telemetry packet
    # player index = 0 -> data starts at HEADER_SIZE
    data = bytearray(HEADER_SIZE + CAR_TELEMETRY_SIZE)
    offset = HEADER_SIZE
    
    # Pack: speed=300, throttle=0.9, steer=0.0, brake=0.1, clutch=0, gear=8, engineRPM=12000
    struct.pack_into('<HfffBbH', data, offset, 300, 0.9, 0.0, 0.1, 0, 8, 12000)
    
    # Pack tyresInnerTemperature (offset+34 from car data start based on our logic)
    struct.pack_into('<BBBB', data, offset + 34, 100, 101, 95, 96)
    
    tel = parse_car_telemetry(bytes(data), 0)
    
    assert tel.speed == 300
    assert abs(tel.throttle - 0.9) < 0.01
    assert tel.gear == 8
    assert tel.engine_rpm == 12000
    assert tel.tyres_inner_temperature == [100, 101, 95, 96]

def test_parse_car_status():
    data = bytearray(HEADER_SIZE + CAR_STATUS_SIZE)
    offset = HEADER_SIZE
    
    # offset + 5: fuelInTank (f), fuelCap (f), fuelRemaining (f)
    struct.pack_into('<fff', data, offset + 5, 100.0, 110.0, 45.5)
    
    stat = parse_car_status(bytes(data), 0)
    
    assert abs(stat.fuel_in_tank - 100.0) < 0.01
    assert abs(stat.fuel_remaining_laps - 45.5) < 0.01
