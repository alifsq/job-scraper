
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.application_emails.models import EmailStatus, EmailType


class ApplicationEmailCreate(BaseModel):
    application_id: int = Field(gt=0)
    template_id: int = Field(gt=0)
    resume_id: int | None = Field(default=None, gt=0)
    email_type: EmailType = EmailType.APPLICATION
    recipient_email: EmailStr


class ApplicationEmailUpdate(BaseModel):
    resume_id: int | None = Field(default=None, gt=0)
    recipient_email: EmailStr | None = None
    subject: str | None = Field(default=None, min_length=1, max_length=255)
    body: str | None = Field(default=None, min_length=1)
    scheduled_at: datetime | None = None


class ApplicationEmailStatusUpdate(BaseModel):
    email_status: EmailStatus


class ApplicationEmailResponse(BaseModel):
    id: int
    application_id: int
    template_id: int | None
    resume_id: int | None
    email_type: EmailType
    recipient_email: EmailStr
    subject: str
    body: str
    email_status: EmailStatus
    scheduled_at: datetime | None
    sent_at: datetime | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ApplicationEmailListResponse(BaseModel):
    total: int
    items: list[ApplicationEmailResponse]
