from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["new", "contacted", "booked", "lost"]


class BusinessCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    city: str = Field(min_length=2, max_length=60)
    info: str = Field(default="", max_length=5000)


class BusinessRead(BusinessCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class LeadCreate(BaseModel):
    business_id: int
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=20)
    service: str = Field(min_length=2, max_length=100)


class LeadRead(LeadCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: Status
    created_at: datetime


class LeadUpdate(BaseModel):
    status: Status


class ChatRequest(BaseModel):
    business_id: int
    message: str = Field(min_length=1, max_length=1000)
    conversation_id: UUID | None = None    # empty on the first message


class ChatReply(BaseModel):
    conversation_id: UUID
    reply: str