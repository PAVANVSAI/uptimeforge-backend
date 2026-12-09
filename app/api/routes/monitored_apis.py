from fastapi import APIRouter,Depends, HTTPException,status
from typing import Annotated
from sqlalchemy import select
from sqlalchemy.orm  import Session
from app.db.database import get
from app.api.deps import get_current_user
from app.models import User,MonitoredAPI
from app.schemas.monitored_api import MonitoredAPICreate,MonitoredAPIResponse,MonitoredAPIUpdate
from app.monitoring.monitor_service import monitor_api
from app.security.url_validator import validate_url

router =APIRouter(prefix="/apis",tags=["APIManagement"])
@router.post("/",response_model=MonitoredAPIResponse,status_code=status.HTTP_201_CREATED)
def create_api(api_in: MonitoredAPICreate,db: Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    try:
        validate_url(str(api_in.url))
    except ValueError as exc:
        raise HTTPException(status_code=400,detail=str(exc))
    new_api=MonitoredAPI(name=api_in.name,url=str(api_in.url),check_interval_seconds=api_in.check_interval_seconds,timeout_seconds=api_in.timeout_seconds,slow_threshold_ms=api_in.slow_threshold_ms,user_id=current_user.user_id)
    db.add(new_api)
    db.commit()
    db.refresh(new_api)
    return new_api
@router.post("/{api_id}/check",status_code=status.HTTP_200_OK)
async def check_api(api_id: int,db: Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    api=db.scalar(select(MonitoredAPI).where(MonitoredAPI.api_id==api_id,MonitoredAPI.user_id==current_user.user_id,MonitoredAPI.is_active.is_(True)))
    if api is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Monitored API Not Found!")
    return await monitor_api(api,db)

@router.get("/",response_model=list[MonitoredAPIResponse])
def list_monitored_apis(db: Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    result = db.execute(select(MonitoredAPI).where(MonitoredAPI.user_id==current_user.user_id))
    apis= result.scalars().all()
    return apis
@router.get("/{api_id}",response_model=MonitoredAPIResponse)
def get_monitored_api(api_id: int,db: Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    api= db.scalar(select(MonitoredAPI).where(MonitoredAPI.api_id==api_id,MonitoredAPI.user_id==current_user.user_id,MonitoredAPI.is_active.is_(True)))
    if api is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Monitored API Not Found!")
    return api
@router.patch("/{api_id}",response_model=MonitoredAPIResponse)
def update_monitored_api(api_id:int,api_in: MonitoredAPIUpdate,db:Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    api=db.scalar(select(MonitoredAPI).where(MonitoredAPI.api_id==api_id,MonitoredAPI.user_id==current_user.user_id,MonitoredAPI.is_active.is_(True)))
    if api is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Monitored API Not Found!")
    update_api= api_in.model_dump(exclude_unset=True)
    if "url" in update_api and update_api["url"] is not None:
        update_api["url"]=str(update_api["url"])
        try:
            validate_url(update_api["url"])
        except ValueError as exc:
            raise HTTPException(status_code=400,detail=str(exc))
    if not update_api:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="No fields provided for update")
    if any(value is None for value in update_api.values()):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Null values are not allowed")
    for field,value in update_api.items():
        setattr(api,field,value)
    db.commit()
    db.refresh(api)
    return api
@router.patch("/{api_id}/activate",response_model=MonitoredAPIResponse)
def activate_api(api_id: int,db: Annotated[Session,Depends(get)],current_user: Annotated[User,Depends(get_current_user)]):
    api=db.scalar(select(MonitoredAPI).where(MonitoredAPI.api_id==api_id,MonitoredAPI.user_id==current_user.user_id))
    if api is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Monitored API Not Found")
    if not api.is_active:
        api.is_active=True
        db.commit()
        db.refresh(api)
    return api
        

@router.delete("/{api_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_monitored_api(api_id:int,db:Annotated[Session,Depends(get)],current_user:Annotated[User,Depends(get_current_user)]):
    api= db.scalar(select(MonitoredAPI).where(MonitoredAPI.api_id==api_id,MonitoredAPI.user_id==current_user.user_id,MonitoredAPI.is_active.is_(True)))
    if api is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Monitored API Not Found")
    api.is_active=False
    db.commit()