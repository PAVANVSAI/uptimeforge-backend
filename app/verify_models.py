from sqlalchemy.orm import configure_mappers
import app.models import notifactions.py
from app.db.database import Base, SessionLocal, engine
from sqlalchemy import inspect, select
from app.models import User, MonitoredAPI, HealthCheck, Incident, Notification

def verify_all():
    print("--- Step 1 & 2: Configuring Mappers & Verifying Relationships ---")
    configure_mappers()
    print("SUCCESS: All relationships and mappers configured correctly!\n")

    print("--- Step 3 & 4: Optional Quick DB Check ---")
    with SessionLocal() as session:
        session.execute(select(User).limit(1))
        print("SUCCESS: Database session and queries operational.")

if __name__ == "__main__":
    verify_all()