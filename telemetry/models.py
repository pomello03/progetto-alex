from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class CarTelemetry:
    speed: int
    throttle: float
    brake: float
    gear: int
    engine_rpm: int
    tyres_inner_temperature: List[int]

@dataclass(frozen=True)
class CarStatus:
    fuel_in_tank: float
    fuel_remaining_laps: float
    ers_store_energy: float
    tyre_wear: List[int]

@dataclass(frozen=True)
class CarDamage:
    tyres_wear: List[float]
    tyres_damage: List[int]
    front_left_wing_damage: int
    rear_wing_damage: int
    floor_damage: int
    engine_damage: int
    gear_box_damage: int

@dataclass(frozen=True)
class MotionEx:
    suspension_position: List[float]
    suspension_velocity: List[float]
