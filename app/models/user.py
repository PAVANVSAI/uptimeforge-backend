from datetime import datetime
from sqlalchemy import BigInteger,Text,String,Integer,Boolean,DateTime,func,Identity
from app.db.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.monitored_api import MonitoredAPI
from sqlalchemy.orm import Mapped,mapped_column,relationship
class User(Base):
    __table_args__ = {"schema": "utf"}
    __tablename__="users"
    user_id: Mapped[int]=mapped_column(BigInteger,Identity(),primary_key=True)
    email: Mapped[str]=mapped_column(String(255),unique=True,nullable=False)
    password_hash: Mapped[str]=mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] =mapped_column(
        DateTime(timezone=True),server_default=func.now(),nullable=False
    )
    monitored_apis: Mapped[list["MonitoredAPI"]] = relationship(
      back_populates="user"
    )