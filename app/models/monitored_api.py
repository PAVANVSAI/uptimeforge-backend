from datetime import datetime
from sqlalchemy import BigInteger,Text,String,Integer,Boolean,DateTime,func,Identity,ForeignKey,text
from app.db.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.health_check import HealthCheck
    from app.models.incident import Incident


from sqlalchemy.orm import Mapped,mapped_column,relationship
class MonitoredAPI(Base):
    __table_args__ = {"schema": "utf"}
    __tablename__="monitored_apis"
    api_id: Mapped[int]=mapped_column(BigInteger,Identity(),primary_key=True)
    user_id: Mapped[int]=mapped_column(BigInteger,ForeignKey("utf.users.user_id"),nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    check_interval_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    timeout_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    slow_threshold_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(
      Boolean, nullable=False, server_default=text("true")
    )
    created_at: Mapped[datetime] =mapped_column(
        DateTime(timezone=True),server_default=func.now(),nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    user: Mapped["User"] = relationship(back_populates="monitored_apis")
    health_checks: Mapped[list["HealthCheck"]] = relationship(
      back_populates="monitored_api", cascade="all, delete-orphan"
    )
    incidents: Mapped[list["Incident"]] = relationship(
      back_populates="monitored_api"
    )