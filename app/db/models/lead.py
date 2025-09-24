from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

class Lead(Base):
    __tablename__ = 'leads'

    id = Column(Integer, primary_key=True, index=True)
    bitrix_id = Column(Integer, unique=True, index=True)
    title = Column(String)
    budget = Column(Numeric(scale=2), nullable=True)
    currency = Column(String, nullable=True)
    lead_type = Column(String, nullable=True)

    assigned_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    message_id = Column(Integer, nullable=True)
    current_stage = Column(String)
    progress = Column(Integer, default=0)
    next_activity = Column(String)
    taken_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.now)
    comment = Column(String, nullable=True)  # 🆕 комментарий от агента
    is_commented = Column(Boolean, default=False)  # 🆕 флаг: оставлен ли комментарий
    stage_set = Column(Boolean, default=False)  # 🆕 флаг: стадия лида обновлена в CRM)

    user = relationship("User", back_populates="leads")