from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.db.database import Base



class UserRole(enum.Enum):
    ADMIN = "admin"
    ROP = "rop"
    TRAINER = "trainer"
    CANDIDATE = "candidate"
    TRAINEE = "trainee"
    AGENT = "agent"


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)

    role = Column(Enum(UserRole), nullable=False)
    # Обучение
    is_training = Column(Boolean, default=False)
    datetime_start_learning = Column(DateTime, nullable=True)
    datetime_end_learning = Column(DateTime, nullable=True)
    progress_learning = Column(Integer, default=0)
    success_training = Column(Boolean, default=False)

    # Личные данные
    telegram_id = Column(Integer, unique=True, index=True)
    bitrix_user_id = Column(Integer, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)

    is_active = Column(Boolean, default=True)
    is_blocked = Column(Boolean, default=False)
    is_employee = Column(Boolean, default=False)
    is_candidate = Column(Boolean, default=False)
    manual_override = Column(Boolean, default=False)
    registered_at = Column(DateTime, default=datetime.now)
    language = Column(String)

    leads = relationship("Lead", back_populates="user")