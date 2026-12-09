from fastapi import FastAPI
from sqlalchemy  import text
from app.db.database import engine
from app.api.routes import auth
from app.api.routes import monitored_apis
from contextlib import asynccontextmanager
from app.scheduler.jobs import start_scheduler,scheduler

@asynccontextmanager
async def lifespan(app:FastAPI):
    start_scheduler()
    yield
    scheduler.shutdown()
app=FastAPI(title="UptimeForge",lifespan=lifespan)
app.include_router(auth.router)
app.include_router(monitored_apis.router)
@app.get("/")
def read_root():
    return {"status": "running","message" :"UptimeForge is running"}
@app.get("/db-check")
def db_check():
    with engine.connect() as connection:
        result=connection.execute(text("SELECT 1")).scalar()
        return {
            "status" :"connected",
            "database":"PostgreSQL",
            "result" : result
        }
