from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from .database import Base

class Inquiry(Base):
    __tablename__ = "inquiries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(40), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(40), nullable=False, default="Needs Manual Review")
    urgency = Column(String(10), nullable=False, default="Medium")
    summary = Column(Text, nullable=False, default="AI analysis is pending manual review.")
    suggested_reply = Column(Text, nullable=False, default="Thank you for contacting us. Our team will review your message and get back to you.")
    status = Column(String(20), nullable=False, default="New", index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
