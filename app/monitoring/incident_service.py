from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models import HealthCheck, Incident
from app.services.notification_service import notify_incident_event


async def evaluate_downtime(api_id: int, latest_status: str, db: Session) -> Incident | None:
    open_incident = db.scalar(
        select(Incident).where(
            Incident.api_id == api_id,
            Incident.incident_type == "DOWNTIME",
            Incident.status == "OPEN",
        )
    )
    if latest_status in ("UP", "DEGRADED"):
        if open_incident is not None:
            try:
                open_incident.status = "RESOLVED"
                open_incident.resolved_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(open_incident)
            except SQLAlchemyError:
                db.rollback()
                raise
            await notify_incident_event(db=db, incident=open_incident, event_type="RESOLVED")
        return open_incident

    if open_incident is not None:
        return open_incident

    recent_checks = db.scalars(
        select(HealthCheck)
        .where(HealthCheck.api_id == api_id)
        .order_by(HealthCheck.checked_at.desc(), HealthCheck.check_id.desc())
        .limit(3)
    ).all()

    if len(recent_checks) == 3 and all(check.status == "DOWN" for check in recent_checks):
        try:
            new_incident = Incident(
                api_id=api_id,
                incident_type="DOWNTIME",
                status="OPEN",
                reason="API returned DOWN for 3 consecutive checks",
            )
            db.add(new_incident)
            db.commit()
            db.refresh(new_incident)
        except SQLAlchemyError:
            db.rollback()
            raise
        await notify_incident_event(db=db, incident=new_incident, event_type="OPENED")
        return new_incident

    return None


async def evaluate_high_latency(api_id: int, latest_status: str, db: Session) -> Incident | None:
    open_incident = db.scalar(
        select(Incident).where(
            Incident.api_id == api_id,
            Incident.incident_type == "HIGH_LATENCY",
            Incident.status == "OPEN",
        )
    )
    if latest_status in ("UP","DOWN"):
        if open_incident is not None:
            try:
                open_incident.status = "RESOLVED"
                open_incident.resolved_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(open_incident)
            except SQLAlchemyError:
                db.rollback()
                raise
            await notify_incident_event(db=db, incident=open_incident, event_type="RESOLVED")
        return open_incident

    if latest_status != "DEGRADED":
        return open_incident

    if open_incident is not None:
        return open_incident

    recent_checks = db.scalars(
        select(HealthCheck)
        .where(HealthCheck.api_id == api_id)
        .order_by(HealthCheck.checked_at.desc(), HealthCheck.check_id.desc())
        .limit(3)
    ).all()

    if len(recent_checks) == 3 and all(check.status == "DEGRADED" for check in recent_checks):
        try:
            new_incident = Incident(
                api_id=api_id,
                incident_type="HIGH_LATENCY",
                status="OPEN",
                reason="API returned DEGRADED for 3 consecutive checks",
            )
            db.add(new_incident)
            db.commit()
            db.refresh(new_incident)
        except SQLAlchemyError:
            db.rollback()
            raise
        await notify_incident_event(db=db, incident=new_incident, event_type="OPENED")
        return new_incident

    return None
