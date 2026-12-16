from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from typing import Annotated

from app.modules.applications.models import (
    ApplicationStatus,
    RejectionReason,
)

CompanyName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=150),
]

PositionName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=150),
]


# ---------- BASE ----------


class ApplicationBase(BaseModel):
    company_name: CompanyName
    position: PositionName
    job_id: int | None = None
    notes: str | None = None


# ---------- CREATE ----------


class ApplicationCreate(ApplicationBase):
    pass


# ---------- UPDATE ----------


class ApplicationUpdate(BaseModel):
    company_name: CompanyName | None = None
    position: PositionName | None = None
    job_id: int | None = None
    notes: str | None = None


# ---------- STATUS UPDATE ----------


class ApplicationStatusUpdate(BaseModel):
    application_status: ApplicationStatus


# ---------- RESPONSE ----------


class ApplicationResponse(ApplicationBase):
    id: int
    application_status: ApplicationStatus

    applied_at: datetime | None
    response_wait_days: int | None
    response_deadline_at: datetime | None
    rejection_reason: RejectionReason | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- LIST RESPONSE ----------


class ApplicationListResponse(BaseModel):
    total: int
    items: list[ApplicationResponse]
