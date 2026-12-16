from datetime import datetime

from pydantic import BaseModel, EmailStr


class GmailAuthorizationResponse(BaseModel):
    authorization_url: str


class GmailConnectionResponse(BaseModel):
    connected: bool
    email: EmailStr | None = None


class EmailSendResponse(BaseModel):
    application_email_id: int
    gmail_message_id: str
    email_status: str
    sent_at: datetime
