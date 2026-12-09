from datetime import datetime,timezone
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Notification,HealthCheck,Incident,MonitoredAPI,User
from app.services.email_service import send_email

async def send_incident_notification(db: Session,incident_id: int,recipient_email: str,event_type:str,subject:str,body: str)->Notification:
    notification= Notification(incident_id=incident_id,recipient_email=recipient_email,event_type=event_type,delivery_status="PENDING")
    db.add(notification)
    db.commit()
    db.refresh(notification)
    try:
        await send_email(recipient=recipient_email,subject=subject,body=body)
        notification.delivery_status ="SENT"
        notification.sent_at=datetime.now(timezone.utc)
    except Exception as exc:
        notification.delivery_status ="FAILED"
        notification.error_message=str(exc)
    db.commit()
    db.refresh(notification)
    return notification

async def notify_incident_event(db: Session,incident: Incident,event_type: str)-> None:
    row= db.execute(select(MonitoredAPI,User.email).join(User,MonitoredAPI.user_id==User.user_id).where(MonitoredAPI.api_id==incident.api_id)).first()
    if row is None:
        return
    api,recipient_email=row
    subject = f"[UptimeForge] {event_type}: {api.name} ({incident.incident_type})"
    body = (
        f"API Name: {api.name}\n"
        f"URL: {api.url}\n"
        f"Incident Type: {incident.incident_type}\n"
        f"Status: {event_type}\n"
        f"Reason: {incident.reason}\n"
    )

    await send_incident_notification(
        db=db,
        incident_id=incident.incident_id,
        recipient_email=recipient_email,
        event_type=event_type,
        subject=subject,
        body=body
    )