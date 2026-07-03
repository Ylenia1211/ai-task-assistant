from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(30), default="open", nullable=False)
    priority = Column(String(30), default="medium", nullable=False)
    due_date = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())