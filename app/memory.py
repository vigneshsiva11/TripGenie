# app/memory.py
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any

@dataclass
class SessionService:
    sessions: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def create_session(self, user_id: str) -> str:
        sid = f"SS-{uuid.uuid4().hex[:8]}"
        self.sessions[sid] = {"user_id": user_id, "created_at": datetime.now().isoformat(), "data": {}, "active": True}
        return sid

    def get(self, session_id: str):
        return self.sessions.get(session_id)

    def update(self, session_id: str, key: str, value):
        if session_id in self.sessions:
            self.sessions[session_id]["data"][key] = value

    def clear(self, session_id: str):
        if session_id in self.sessions:
            self.sessions[session_id]["data"].clear()

@dataclass
class MemoryBank:
    store: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def save_pref(self, user_id: str, pref: Dict[str, Any]):
        if user_id not in self.store:
            self.store[user_id] = {"prefs": {}, "trips": []}
        self.store[user_id]["prefs"].update(pref)

    def add_trip(self, user_id: str, trip_summary: Dict[str, Any]):
        if user_id not in self.store:
            self.store[user_id] = {"prefs": {}, "trips": []}
        self.store[user_id]["trips"].append(trip_summary)

    def get(self, user_id: str):
        return self.store.get(user_id, {})
