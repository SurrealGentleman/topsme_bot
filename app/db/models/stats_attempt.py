from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.database import Base


class StatsAttempt(Base):
    __tablename__ = 'stats_attempt'

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))
    block_id = Column(Integer)
    question_id = Column(Integer)
    is_correct = Column(Integer, default=0)  # 0 / 1
    time_start = Column(DateTime, default=datetime.now)
    time_end = Column(DateTime, nullable=True)
