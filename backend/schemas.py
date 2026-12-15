"""Request validation schemas for DawaAI's local demo API."""
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field

class VerificationRequest(BaseModel):
    verification_status: Literal["approved", "rejected", "needs_clarification"]
    reviewed_by: str = Field(min_length=1)
    reviewer_role: Literal["physician", "pharmacist"]
    review_notes: str | None = None
    reviewed_medicines: list[dict] | None = None

class ReminderRequest(BaseModel):
    prescription_id: str
    medicine_id: str
    slot: Literal["morning", "afternoon", "evening", "night", "other"]
    notification_time: str
    timezone: str
    enabled: bool = True
    start_date: date
    end_date: date

class StatusRequest(BaseModel):
    status: Literal["pending", "completed", "skipped"]
    updated_by: str = "patient"

class AccessibilityFeedback(BaseModel):
    icon_visibility: Literal["clear", "too_small", "unclear"]
    layout_difficulty: Literal["comfortable", "too_crowded", "difficult_to_follow"]
