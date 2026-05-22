import time
import json
from typing import Dict, Any

class ContextAggregator:
    def __init__(self, interval_s: float = 5.0):
        self.state: Dict[str, Any] = {}
        self.interval_s = interval_s
        self.last_snapshot_time = time.time()
        self.dirty = False

    def update(self, deltas: Dict[str, Any]):
        if deltas:
            self.state.update(deltas)
            self.dirty = True

    def should_emit(self) -> bool:
        return self.dirty and (time.time() - self.last_snapshot_time) >= self.interval_s

    def emit_snapshot(self) -> str:
        self.last_snapshot_time = time.time()
        self.dirty = False
        return json.dumps(self.state)
