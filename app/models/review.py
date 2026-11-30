import logging
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from app.core.database import Base

logger = logging.getLogger(__name__)


class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    display_name = Column(String)
    stars = Column(Integer)
    comment = Column(Text)
    approved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    # Admin-only. "rejected" keeps a turned-down review (and your reply to
    # it) on file instead of deleting it. admin_reply is a private note
    # saved next to the review -- it is never shown publicly and never
    # emailed to the reviewer.
    rejected = Column(Boolean, default=False)
    admin_reply = Column(Text, nullable=True)
