from typing import Any, Dict
from config import DELTA_THRESHOLDS

class DeltaFilter:
    def __init__(self):
        self.last_state: Dict[str, Any] = {}

    def filter_telemetry(self, telemetry) -> Dict[str, Any]:
        deltas = {}
        
        # Speed check
        if abs(telemetry.speed - self.last_state.get('speed', 0)) >= DELTA_THRESHOLDS['speed']:
            deltas['speed'] = telemetry.speed
            self.last_state['speed'] = telemetry.speed
            
        # Gear check (always update if changed)
        if telemetry.gear != self.last_state.get('gear', -1):
            deltas['gear'] = telemetry.gear
            self.last_state['gear'] = telemetry.gear
            
        # Tyre temp check (max difference across any tyre)
        last_temps = self.last_state.get('tyres_inner_temperature', [0,0,0,0])
        if any(abs(n - o) >= DELTA_THRESHOLDS['tyre_temp'] for n, o in zip(telemetry.tyres_inner_temperature, last_temps)):
            deltas['tyres_inner_temperature'] = telemetry.tyres_inner_temperature
            self.last_state['tyres_inner_temperature'] = telemetry.tyres_inner_temperature

        # Throttle check
        if abs(telemetry.throttle - self.last_state.get('throttle', 0)) >= DELTA_THRESHOLDS['throttle']:
            deltas['throttle'] = telemetry.throttle
            self.last_state['throttle'] = telemetry.throttle
            
        # Brake check
        if abs(telemetry.brake - self.last_state.get('brake', 0)) >= DELTA_THRESHOLDS['brake']:
            deltas['brake'] = telemetry.brake
            self.last_state['brake'] = telemetry.brake
            
        # RPM check
        if abs(telemetry.engine_rpm - self.last_state.get('engine_rpm', 0)) >= DELTA_THRESHOLDS['engine_rpm']:
            deltas['engine_rpm'] = telemetry.engine_rpm
            self.last_state['engine_rpm'] = telemetry.engine_rpm

        return deltas

    def filter_status(self, status) -> Dict[str, Any]:
        deltas = {}
        if abs(status.fuel_remaining_laps - self.last_state.get('fuel_remaining_laps', 0)) >= DELTA_THRESHOLDS['fuel']:
            deltas['fuel_remaining_laps'] = status.fuel_remaining_laps
            self.last_state['fuel_remaining_laps'] = status.fuel_remaining_laps
            
        if abs(status.ers_store_energy - self.last_state.get('ers_energy_pct', 0)) >= DELTA_THRESHOLDS['ers']:
            # Convert to percentage assuming max ERS is 4,000,000 Joules
            ers_pct = (status.ers_store_energy / 4000000.0) * 100.0
            if ers_pct > 100.0: ers_pct = 100.0
            deltas['ers_energy_pct'] = ers_pct
            self.last_state['ers_energy_pct'] = status.ers_store_energy

        return deltas

    def filter_damage(self, damage) -> Dict[str, Any]:
        deltas = {}
        last_wear = self.last_state.get('tyres_wear', [0,0,0,0])
        if any(abs(n - o) >= DELTA_THRESHOLDS['tyre_wear'] for n, o in zip(damage.tyres_wear, last_wear)):
            deltas['tyres_wear'] = damage.tyres_wear
            self.last_state['tyres_wear'] = damage.tyres_wear
        return deltas
