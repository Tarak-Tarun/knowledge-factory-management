# app/schemas/submission.py

from pydantic import BaseModel
from uuid import UUID
from datetime import date, datetime


class SubmissionCreate(BaseModel):
    user_id: UUID
    submitted_for: date
    content: str


class SubmissionUpdate(BaseModel):
    content: str


class SubmissionResponse(BaseModel):
    id: UUID
    user_id: UUID
    submitted_for: date
    content: str
    created_at: datetime

    class Config:
        from_attributes = True