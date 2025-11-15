# app/tools.py
import uuid
import time
import threading
from typing import List, Dict, Any, Optional

# Placeholders: replace with real provider API calls when ready.
def search_flights(origin: str, destination: str, depart_date: str,
                return_date: Optional[str] = None, adults: int = 1, max_results: int = 5) -> List[Dict[str, Any]]:
    # MOCK: return synthetic options
    base = 3500 + (abs(hash(destination)) % 2500)
    options = []
    for i in range(max_results):
        options.append({
            "id": f"FL-{uuid.uuid4().hex[:8]}",
            "carrier": ["IndiGo","Vistara","Air India","SpiceJet"][i % 4],
            "price": base + i * 700,
            "depart_time": f"{depart_date}T0{8+i}:00",
            "arrive_time": f"{depart_date}T1{2+i}:00",
            "duration_mins": 90 + i*20,
            "stops": 0 if i%2==0 else 1,
            "booking_url": f"https://example.com/book/flight/{uuid.uuid4().hex[:8]}"
        })
    return options

def search_hotels(location: str, checkin: str, checkout: str, guests: int = 1, max_results: int = 5) -> List[Dict[str, Any]]:
    base = 1400 + (abs(hash(location)) % 1000)
    options = []
    nights = max(1, (1 + 0))
    for i in range(max_results):
        options.append({
            "id": f"HT-{uuid.uuid4().hex[:8]}",
            "name": f"Hotel-{i+1}",
            "rating": round(3.8 + (i%3)*0.3,1),
            "price_per_night": base + i*300,
            "total_price": (base + i*300) * nights,
            "booking_url": f"https://example.com/book/hotel/{uuid.uuid4().hex[:8]}",
            "distance_km": round(0.5 + i*0.8, 2)
        })
    return options

def search_activities(location: str, interests: List[str], date_range: Dict[str, str], radius_km: float = 10.0, max_results: int = 6) -> List[Dict[str, Any]]:
    samples = [
        {"title":"Beach Walk", "category":"outdoor", "duration_mins":60},
        {"title":"Local Market", "category":"culture", "duration_mins":120},
        {"title":"Museum Visit", "category":"culture", "duration_mins":90},
        {"title":"Cooking Class", "category":"food", "duration_mins":150},
        {"title":"Boat Ride", "category":"outdoor", "duration_mins":100},
        {"title":"City Cycle Tour", "category":"active", "duration_mins":90}
    ]
    activities = []
    for i in range(max_results):
        s = samples[i % len(samples)]
        activities.append({
            "id": f"POI-{uuid.uuid4().hex[:8]}",
            "title": s["title"],
            "category": s["category"],
            "duration_mins": s["duration_mins"],
            "rating": round(4.0 - (i%3)*0.2, 1),
            "booking_url": f"https://example.com/book/activity/{uuid.uuid4().hex[:8]}",
            "notes": f"Suggested for {', '.join(interests) if interests else 'general visitors'}"
        })
    return activities

# PriceWatch Job (demo)
class PriceWatchJob:
    def __init__(self, item_type: str, item_id: str, current_price: float, target_price: float):
        self.job_id = f"PW-{uuid.uuid4().hex[:8]}"
        self.item_type = item_type
        self.item_id = item_id
        self.current_price = current_price
        self.target_price = target_price
        self.active = True
        self.history = []

    def start(self, callback=None, poll_times=3, interval=60):
        def _loop():
            for i in range(poll_times):
                if not self.active:
                    break
                observed = max(0, self.current_price - i * 100 + (abs(hash(self.item_id)) % 40))
                self.history.append({"timestamp": time.time(), "observed_price": observed})
                if callback and observed <= self.target_price:
                    callback({"job_id": self.job_id, "observed_price": observed})
                    break
                time.sleep(min(2, interval))
            self.active = False
        t = threading.Thread(target=_loop, daemon=True)
        t.start()
        return self
