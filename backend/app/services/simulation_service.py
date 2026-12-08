from __future__ import annotations

from dataclasses import dataclass
from threading import RLock


@dataclass
class ReplayState:
    status: str = "paused"
    speed: float = 1.0
    cursor: int = 0
    model_name: str | None = None


class SimulationController:
    def __init__(self):
        self._states: dict[str, ReplayState] = {}
        self._lock = RLock()

    def create(self, session_id: str, speed: float, model_name: str | None = None) -> ReplayState:
        with self._lock:
            self._states[session_id] = ReplayState(status="paused", speed=speed, cursor=0, model_name=model_name)
            return self._states[session_id]

    def get(self, session_id: str) -> ReplayState | None:
        with self._lock:
            return self._states.get(session_id)

    def update(self, session_id: str, *, status: str | None = None, speed: float | None = None,
               cursor: int | None = None) -> ReplayState | None:
        with self._lock:
            state = self._states.get(session_id)
            if not state:
                return None
            if status is not None:
                state.status = status
            if speed is not None:
                state.speed = speed
            if cursor is not None:
                state.cursor = cursor
            return state


simulation_controller = SimulationController()
