from datetime import datetime
from decimal import Decimal
from sqlalchemy import (BigInteger,DateTime,ForeignKey,Identity,Integer,Numeric,String,Text,func
)
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.monitored_api import MonitoredAPI
from sqlalchemy.orm import  Mapped, mapped_column,relationship
from app.db.database import Base
class HealthCheck(Base):
  __tablename__ = "health_checks"
  __table_args__ = {"schema": "utf"}

  check_id: Mapped[int] = mapped_column(
      BigInteger, Identity(), primary_key=True
  )
  api_id: Mapped[int] = mapped_column(
      BigInteger, ForeignKey("utf.monitored_apis.api_id"), nullable=False
  )
  checked_at: Mapped[datetime] = mapped_column(
      DateTime(timezone=True), nullable=False, server_default=func.now()
  )
  response_time_ms: Mapped[Decimal | None] = mapped_column(
      Numeric(10, 2), nullable=True
  )
  http_status_code: Mapped[int | None] = mapped_column(
      Integer, nullable=True
  )
  status: Mapped[str] = mapped_column(String(20), nullable=False)
  error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
  monitored_api: Mapped["MonitoredAPI"] = relationship(
      back_populates="health_checks"
  )