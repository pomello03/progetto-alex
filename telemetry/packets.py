import struct
from telemetry.models import CarTelemetry, CarStatus, CarDamage, MotionEx
from telemetry.header import HEADER_SIZE

# F1 24/25 UDP Constants
CAR_TELEMETRY_SIZE = 60
CAR_STATUS_SIZE = 47
CAR_DAMAGE_SIZE = 42

# Offsets relative to start of car data block
# Car Telemetry (Packet 6)
TEL_OFF_SPEED = 0       # uint16
TEL_OFF_THROTTLE = 2    # float
TEL_OFF_BRAKE = 10      # float
TEL_OFF_GEAR = 15       # int8
TEL_OFF_RPM = 16        # uint16
TEL_OFF_TYRE_TEMP = 34  # uint8 * 4 (RL, RR, FL, FR)

# Car Status (Packet 7)
STAT_OFF_FUEL_IN_TANK = 5   # float
STAT_OFF_FUEL_REMAINING = 13 # float
STAT_OFF_ERS_STORE = 29     # float

# Car Damage (Packet 10)
DAM_OFF_TYRE_WEAR = 0   # float * 4

def parse_car_telemetry(data: bytes, player_index: int) -> CarTelemetry:
    offset = HEADER_SIZE + (player_index * CAR_TELEMETRY_SIZE)
    
    speed, throttle, brake = struct.unpack_from('<Hff', data, offset + TEL_OFF_SPEED)
    # We skip steer/clutch for now as per original logic but use correct offsets
    gear = struct.unpack_from('<b', data, offset + TEL_OFF_GEAR)[0]
    engine_rpm = struct.unpack_from('<H', data, offset + TEL_OFF_RPM)[0]
    
    temps = struct.unpack_from('<BBBB', data, offset + TEL_OFF_TYRE_TEMP)
    
    return CarTelemetry(
        speed=speed,
        throttle=throttle,
        brake=brake,
        gear=gear,
        engine_rpm=engine_rpm,
        tyres_inner_temperature=list(temps)
    )

def parse_car_status(data: bytes, player_index: int) -> CarStatus:
    offset = HEADER_SIZE + (player_index * CAR_STATUS_SIZE)
    
    fuel_in, fuel_rem = struct.unpack_from('<f4xf', data, offset + STAT_OFF_FUEL_IN_TANK)
    ers_store = struct.unpack_from('<f', data, offset + STAT_OFF_ERS_STORE)[0]
    
    return CarStatus(
        fuel_in_tank=fuel_in,
        fuel_remaining_laps=fuel_rem,
        ers_store_energy=ers_store,
        tyre_wear=[0, 0, 0, 0] # Moved to damage packet
    )

def parse_car_damage(data: bytes, player_index: int) -> CarDamage:
    offset = HEADER_SIZE + (player_index * CAR_DAMAGE_SIZE)
    
    wear = struct.unpack_from('<ffff', data, offset + DAM_OFF_TYRE_WEAR)
    
    return CarDamage(
        tyres_wear=list(wear),
        tyres_damage=[int(w) for w in wear], # Simplified for now
        front_left_wing_damage=0,
        rear_wing_damage=0,
        floor_damage=0,
        engine_damage=0,
        gear_box_damage=0
    )
