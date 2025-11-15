# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()  # loads .env in local dev

CONFIG = {
    "TEAM": os.getenv("TEAM", "TripGenie"),
    "HOST": os.getenv("APP_HOST", "0.0.0.0"),
    "PORT": int(os.getenv("APP_PORT", 8000)),
    "MODEL": os.getenv("MODEL", "mock-llm"),
    "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
    "AMADEUS_API_KEY": os.getenv("AMADEUS_API_KEY"),
    "AMADEUS_API_SECRET": os.getenv("AMADEUS_API_SECRET"),
    "SKYSCANNER_API_KEY": os.getenv("SKYSCANNER_API_KEY"),
    "GOOGLE_PLACES_KEY": os.getenv("GOOGLE_PLACES_KEY"),
    "TWILIO_SID": os.getenv("TWILIO_ACCOUNT_SID"),
    "TWILIO_TOKEN": os.getenv("TWILIO_AUTH_TOKEN"),
    "SMTP_HOST": os.getenv("SMTP_HOST"),
    "SMTP_PORT": int(os.getenv("SMTP_PORT") or 587),
    "SMTP_USER": os.getenv("SMTP_USER"),
    "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
    "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO")
}
