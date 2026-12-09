from datetime import datetime
from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column,relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.monitored_api import MonitoredAPI
    from app.models.notification import Notification
from app.db.database import Base


class Incident(Base):
  __tablename__ = "incidents"
  __table_args__ = {"schema": "utf"}

  incident_id: Mapped[int] = mapped_column(
      BigInteger, Identity(), primary_key=True
  )
  api_id: Mapped[int] = mapped_column(
      BigInteger, ForeignKey("utf.monitored_apis.api_id"), nullable=False
  )
  incident_type: Mapped[str] = mapped_column(String(30), nullable=False)
  status: Mapped[str] = mapped_column(String(20), nullable=False)
  started_at: Mapped[datetime] = mapped_column(
      DateTime(timezone=True), nullable=False, server_default=func.now()
  )
  resolved_at: Mapped[datetime | None] = mapped_column(
      DateTime(timezone=True), nullable=True
  )
  reason: Mapped[str | None] = mapped_column(Text, nullable=True)
  monitored_api: Mapped["MonitoredAPI"] = relationship(
      back_populates="incidents"
  )
  notifications: Mapped[list["Notification"]] = relationship(
      back_populates="incident"
  )
  
