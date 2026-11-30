import logging
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from app.core.database import Base

logger = logging.getLogger(__name__)


# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, nullable=True)
    password_hash = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    reset_token_hash = Column(String, nullable=True)
    reset_token_expires = Column(DateTime, nullable=True)
    is_premium = Column(Boolean, default=False)
    stripe_customer_id = Column(String, nullable=True)
    premium_expires_at = Column(DateTime, nullable=True)
    splits_this_period = Column(Integer, default=0)
    splits_period_start = Column(DateTime, nullable=True)
    notation_month = Column(String, nullable=True)   # "YYYY-MM" of the free sheet-music count
    notation_used = Column(Text, nullable=True)      # JSON list of "stemid:instrument" used that month
