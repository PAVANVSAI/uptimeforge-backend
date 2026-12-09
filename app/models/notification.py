from datetime import datetime
from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    func,
    text
)
from sqlalchemy.orm import Mapped, mapped_column,relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.incident import Incident
from app.db.database import Base


class Notification(Base):
  __tablename__ = "notifications"
  __table_args__ = {"schema": "utf"}

  notification_id: Mapped[int] = mapped_column(
      BigInteger, Identity(), primary_key=True
  )
  incident_id: Mapped[int] = mapped_column(
      BigInteger, ForeignKey("utf.incidents.incident_id"), nullable=False
  )
  event_type: Mapped[str] = mapped_column(String(30), nullable=False)
  recipient_email: Mapped[str] = mapped_column(String(255), nullable=False)
  delivery_status: Mapped[str] = mapped_column(
      String(20), nullable=False, server_default=text("'PENDING'")
  )
  created_at: Mapped[datetime] = mapped_column(
      DateTime(timezone=True), nullable=False, server_default=func.now()
  )
  sent_at: Mapped[datetime | None] = mapped_column(
      DateTime(timezone=True), nullable=True
  )
  error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
  incident: Mapped["Incident"] = relationship(back_populates="notifications")

