from app.models import MonitoredAPI
from sqlalchemy.orm import Session
from app.models import HealthCheck
from app.security.url_validator import validate_url
from app.monitoring.incident_service import evaluate_downtime,evaluate_high_latency
from app.monitoring.http_checker import check_api,classify_status
async def monitor_api(api: MonitoredAPI,db: Session):
    if not api.is_active:
        return None
    try:
        validate_url(api.url)
    except ValueError as exc:
        raise ValueError(f"Unsafe monitoring URL: {exc}")
    result = check_api(url=api.url,timeout=api.timeout_seconds)
    health_status =classify_status(
        status_code=result["status_code"],
        response_time_ms=result["response_time_ms"],
        slow_threshold_ms=api.slow_threshold_ms,
        request_success=result["success"]
    )
    health_check =HealthCheck(
        api_id=api.api_id,
        status=health_status,
        response_time_ms=result["response_time_ms"],
        http_status_code=result["status_code"],
        error_message=result["error_message"]
    )
    db.add(health_check)
    db.commit()
    db.refresh(health_check)
    await evaluate_downtime(api_id=api.api_id,latest_status=health_status,db=db)
    await evaluate_high_latency(api_id=api.api_id,latest_status=health_status,db=db)
    return health_check