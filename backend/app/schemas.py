from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field

Category = Literal["Sales", "Support", "Appointment", "Billing", "Spam", "Needs Manual Review"]
Urgency = Literal["Low", "Medium", "High"]
Status = Literal["New", "Reviewed", "Resolved"]

class InquiryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=5, max_length=40)
    message: str = Field(min_length=5, max_length=5000)

class TriageResult(BaseModel):
    category: Category
    urgency: Urgency
    summary: str = Field(min_length=1, max_length=1000)
    suggested_reply: str = Field(min_length=1, max_length=2000)

class StatusUpdate(BaseModel):
    status: Status

class InquiryOut(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    message: str
    category: str
    urgency: str
    summary: str
    suggested_reply: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
