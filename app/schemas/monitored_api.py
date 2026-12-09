from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,HttpUrl

class MonitoredAPICreate(BaseModel):
    name: str=Field(...,min_length=1,max_length=50)
    url: HttpUrl
    check_interval_seconds: int =Field(...,ge=5,le=86400)
    timeout_seconds:int =Field(...,ge=1,le=120)
    slow_threshold_ms: int=Field(...,ge=1)

class MonitoredAPIUpdate(BaseModel):
    name:str |None =Field(default=None,min_length=1,max_length=50)
    url: HttpUrl |None=None
    check_interval_seconds: int|None=Field(default=None,ge=5,le=86400)
    timeout_seconds:int |None =Field(default=None,ge=1,le=120)
    slow_threshold_ms: int | None = Field(default=None, ge=1)

class MonitoredAPIResponse(BaseModel):
    api_id: int
    user_id: int
    name: str
    url: str
    check_interval_seconds: int
    timeout_seconds: int
    slow_threshold_ms: int
    created_at: datetime
    updated_at: datetime
    is_active: bool
    model_config = ConfigDict(from_attributes=True)