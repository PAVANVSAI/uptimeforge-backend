from apscheduler.schedulers.background import BackgroundScheduler
from app.db.database import SessionLocal
from app.models import MonitoredAPI
from sqlalchemy import select
import asyncio
from app.monitoring.monitor_service import monitor_api

scheduler=BackgroundScheduler()
async def _monitor_active_apis(active_apis,db):
    for api in active_apis:
        try:
            await monitor_api(api,db)
        except Exception as exc:
            print(f"Error monitoring API {api.api_id}: {exc}")
            db.rollback()

def run_monitoring():
    db=SessionLocal()
    try:
        query=select(MonitoredAPI).where(MonitoredAPI.is_active.is_(True))
        active_apis=db.scalars(query).all()
        asyncio.run(_monitor_active_apis(active_apis,db))
    finally:
        db.close()

def start_scheduler():
    scheduler.add_job(run_monitoring,trigger="interval",seconds=30,replace_existing=True)
    scheduler.start()
