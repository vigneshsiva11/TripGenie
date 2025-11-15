# app/logger.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any

@dataclass
class AgentLogger:
    logs: List[Dict[str, Any]] = field(default_factory=list)

    def _record(self, level: str, event: str, details: Dict[str, Any] = None):
        self.logs.append({
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "event": event,
            "details": details or {}
        })

    def info(self, event: str, details: Dict[str, Any] = None):
        self._record("INFO", event, details)

    def warning(self, event: str, details: Dict[str, Any] = None):
        self._record("WARNING", event, details)

    def error(self, event: str, details: Dict[str, Any] = None):
        self._record("ERROR", event, details)

    def get_recent(self, n=50):
        return self.logs[-n:]

    def export(self, path="tripgenie_logs.json"):
        import json
        with open(path, "w") as f:
            json.dump(self.logs, f, indent=2)
        return path
