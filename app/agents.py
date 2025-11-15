# app/agents.py
from .memory import SessionService, MemoryBank
from .logger import AgentLogger
from . import tools
from typing import Dict, Any
from datetime import datetime, timedelta
import threading
import uuid
import time


# -------------------------------------------------------------------------
# COORDINATOR AGENT
# -------------------------------------------------------------------------
class CoordinatorAgent:
    def __init__(self, sessions: SessionService, memory: MemoryBank, logger: AgentLogger):
        self.sessions = sessions
        self.memory = memory
        self.logger = logger

    def create_session(self, user_id: str):
        sid = self.sessions.create_session(user_id)
        self.logger.info("session_created", {"session_id": sid, "user_id": user_id})
        return sid

    def handle_plan_request(self, session_id: str, constraints: Dict[str, Any]):
        planner = PlannerAgent(self.sessions, self.memory, self.logger)
        itinerary = planner.create_itinerary(session_id, constraints)
        self.sessions.update(session_id, "current_itinerary", itinerary)
        return itinerary


# -------------------------------------------------------------------------
# PLANNER AGENT
# -------------------------------------------------------------------------
class PlannerAgent:
    def __init__(self, sessions: SessionService, memory: MemoryBank, logger: AgentLogger):
        self.sessions = sessions
        self.memory = memory
        self.logger = logger

    def create_itinerary(self, session_id: str, constraints: Dict[str, Any]):
        origin = constraints["origin"]
        destination = constraints["destination"]
        depart = constraints["depart_date"]
        days = constraints.get("days", 3)
        adults = constraints.get("adults", 1)

        self.logger.info("planner_search_start", {"origin": origin, "destination": destination})

        flights = tools.search_flights(origin, destination, depart, adults=adults, max_results=4)
        hotels = tools.search_hotels(destination, depart,
                                     (datetime.fromisoformat(depart) + timedelta(days=days)).date().isoformat(),
                                     guests=adults, max_results=4)
        activities = tools.search_activities(
            destination,
            constraints.get("interests", []),
            {"start": depart,
             "end": (datetime.fromisoformat(depart) + timedelta(days=days)).date().isoformat()},
            max_results=8
        )

        chosen_flight = min(flights, key=lambda x: x["price"])
        chosen_hotel = sorted(hotels, key=lambda x: (x["rating"] * -1, x["price_per_night"]))[0] if hotels else None

        daily_plan = []
        for d in range(days):
            slice_acts = activities[d::days][:3]
            daily_plan.append({
                "date": (datetime.fromisoformat(depart) + timedelta(days=d)).date().isoformat(),
                "activities": slice_acts
            })

        total = chosen_flight["price"] + (chosen_hotel["total_price"] if chosen_hotel else 0)

        itinerary = {
            "itinerary_id": f"IT-{uuid.uuid4().hex[:8]}",
            "origin": origin,
            "destination": destination,
            "depart_date": depart,
            "days": days,
            "flight": chosen_flight,
            "hotel": chosen_hotel,
            "daily_plan": daily_plan,
            "summary": {
                "total_estimated_cost": total,
                "flight_summary": {"carrier": chosen_flight["carrier"], "price": chosen_flight["price"]},
                "hotel_summary": {
                    "name": chosen_hotel["name"] if chosen_hotel else None,
                    "total_price": chosen_hotel["total_price"] if chosen_hotel else None
                }
            },
            "created_at": datetime.now().isoformat()
        }

        # Save trip summary in long-term memory
        self.memory.add_trip(self.sessions.get(session_id)["user_id"], {
            "itinerary_id": itinerary["itinerary_id"],
            "summary": itinerary["summary"],
            "created_at": itinerary["created_at"]
        })

        self.logger.info("itinerary_created", {"session_id": session_id, "itinerary_id": itinerary["itinerary_id"]})

        return itinerary


# -------------------------------------------------------------------------
# MONITOR AGENT (Updated with AUTOMATIC notification trigger)
# -------------------------------------------------------------------------
class MonitorAgent:
    def __init__(self, logger: AgentLogger):
        self.logger = logger
        self.jobs = {}  # All monitor jobs in memory

    def start_monitor(self, itinerary: Dict[str, Any], session_id: str,
                      poll_interval_seconds: int = 60,
                      auto_initial_event: bool = True):
        """
        Start background monitoring for an itinerary.
        Sends 1 immediate demo alert + periodic simulated alerts.
        """
        job_id = f"MN-{uuid.uuid4().hex[:8]}"
        job = {
            "job_id": job_id,
            "itinerary_id": itinerary["itinerary_id"],
            "active": True
        }
        self.jobs[job_id] = job

        self.logger.info("monitor_started", {
            "job_id": job_id,
            "itinerary_id": itinerary["itinerary_id"]
        })

        def loop():
            # ----------------------------
            # 🔥 Auto initial alert
            # ----------------------------
            if auto_initial_event:
                event0 = {
                    "type": "initial_alert",
                    "message": f"Monitoring started for itinerary {itinerary['itinerary_id']}"
                }
                NotifierAgent(self.logger).send_notification(session_id, event0)
                self.logger.info("monitor_event", {"job_id": job_id, "event": event0})

            # ----------------------------
            # 🔁 Monitoring Loop (3 iterations)
            # ----------------------------
            for i in range(3):
                if not job["active"]:
                    break

                flight = itinerary.get("flight", {})
                trigger_condition = (hash(flight.get("id", "")) % 5 == i) or (i == 2)

                if trigger_condition:
                    event = {
                        "type": "flight_update" if i % 2 == 0 else "travel_alert",
                        "flight_id": flight.get("id"),
                        "delay_minutes": 20 + (i * 10),
                        "note": f"Auto event iteration {i}"
                    }

                    NotifierAgent(self.logger).send_notification(session_id, event)
                    self.logger.info("monitor_event", {"job_id": job_id, "event": event})

                time.sleep(min(2, poll_interval_seconds))

            job["active"] = False
            self.logger.info("monitor_completed", {"job_id": job_id})

        t = threading.Thread(target=loop, daemon=True)
        t.start()

        return job_id

    # Return all active & completed jobs
    def list_jobs(self):
        return {
            jid: {
                "itinerary_id": j["itinerary_id"],
                "active": j["active"]
            }
            for jid, j in self.jobs.items()
        }

    # Manual notification trigger
    def trigger_job(self, job_id: str, session_id: str, event: Dict[str, Any] = None):
        if job_id not in self.jobs:
            raise ValueError("job_id not found")

        if event is None:
            event = {
                "type": "manual_alert",
                "message": "This is a forced demo alert"
            }

        NotifierAgent(self.logger).send_notification(session_id, event)
        self.logger.info("monitor_triggered", {"job_id": job_id, "session_id": session_id, "event": event})

        return event


# -------------------------------------------------------------------------
# NOTIFIER AGENT
# -------------------------------------------------------------------------
class NotifierAgent:
    def __init__(self, logger: AgentLogger):
        self.logger = logger

    def send_notification(self, session_id: str, event: Dict[str, Any]):
        # In production: Twilio / Email / Push Notifications
        print(f"[NOTIFICATION] session={session_id} event={event}")
        self.logger.info("notification_sent", {"session_id": session_id, "event": event})
        return True
