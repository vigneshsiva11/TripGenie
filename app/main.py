# app/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .memory import SessionService, MemoryBank
from .logger import AgentLogger
from .agents import CoordinatorAgent, MonitorAgent
from .config import CONFIG
from typing import Optional
from .agents import NotifierAgent  # if not already imported


app = FastAPI(title="TripGenie", version="1.0.0")

sessions = SessionService()
memory = MemoryBank()
logger = AgentLogger()
coordinator = CoordinatorAgent(sessions, memory, logger)
monitor_agent = MonitorAgent(logger)

class PlanRequest(BaseModel):
    user_id: str
    origin: str
    destination: str
    depart_date: str  # YYYY-MM-DD
    days: int = 3
    adults: int = 1
    budget: int = 0
    interests: list = []

@app.post("/session/create")
def create_session(user_id: str):
    sid = coordinator.create_session(user_id)
    return {"session_id": sid}

@app.post("/plan")
def plan_trip(req: PlanRequest):
    session_id = coordinator.sessions.create_session(req.user_id)
    try:
        itinerary = coordinator.handle_plan_request(session_id, req.dict())
        return {"session_id": session_id, "itinerary": itinerary}
    except Exception as e:
        logger.error("plan_failed", {"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/monitor/start")
def start_monitor(session_id: str):
    s = sessions.get(session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    itinerary = s.get("data", {}).get("current_itinerary")
    if not itinerary:
        raise HTTPException(status_code=400, detail="No itinerary in session")
    job_id = monitor_agent.start_monitor(itinerary, session_id)
    return {"job_id": job_id}

@app.get("/sessions/{session_id}")
def get_session(session_id: str):
    s = sessions.get(session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Session not found")
    return s

@app.get("/logs")
def get_logs(limit: int = 50):
    return logger.get_recent(limit)



@app.get("/monitor/jobs")
def list_monitor_jobs():
    """Return current monitor jobs and statuses."""
    return monitor_agent.list_jobs()

@app.post("/monitor/trigger")
def trigger_monitor(session_id: str, job_id: Optional[str] = None):
    """
    Force a demo notification for a given job_id.
    If job_id is not provided, trigger the first active job for session_id (if any).
    """
    # find job_id if not provided
    if not job_id:
        # look for a job that belongs to a session's itinerary
        for jid, j in monitor_agent.jobs.items():
            # if job belongs to the session's itinerary (no strict mapping stored) we'll allow triggering
            job_id = jid
            break
    if not job_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No monitor jobs found")
    try:
        event = monitor_agent.trigger_job(job_id, session_id)
        return {"status": "triggered", "job_id": job_id, "event": event}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
