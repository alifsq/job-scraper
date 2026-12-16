import asyncio
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.applications.models import Application
from app.modules.email_sender.service import EmailSenderService
from app.modules.email_templates.models import EmailTemplate
from app.modules.resumes.models import Resume
from app.modules.application_emails.models import ApplicationEmail, EmailStatus
from app.modules.application_emails.repository import ApplicationEmailRepository
from app.modules.application_emails.schemas import (
    ApplicationEmailCreate,
    ApplicationEmailUpdate,
)


class ApplicationEmailService:
    def __init__(
        self,
        repository: ApplicationEmailRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session
        self.email_sender = EmailSenderService()

    async def validate_references(
        self,
        application_id: int | None = None,
        template_id: int | None = None,
        resume_id: int | None = None,
    ):
        application = None
        template = None

        if application_id is not None:
            application = await self.session.get(Application, application_id)
            if not application:
                raise ValueError("Application not found")

        if template_id is not None:
            template = await self.session.get(EmailTemplate, template_id)
            if not template:
                raise ValueError("Email template not found")

            if not template.is_active:
                raise ValueError("Email template is inactive")

        if resume_id is not None:
            resume = await self.session.get(Resume, resume_id)
            if not resume:
                raise ValueError("Resume not found")

        return application, template

    @staticmethod
    def render_template(template_text: str, context: dict) -> str:
        for key, value in context.items():
            template_text = template_text.replace(
                "{{" + key + "}}",
                str(value or ""),
            )

        return template_text

    async def create(self, data: ApplicationEmailCreate):
        application, template = await self.validate_references(
            application_id=data.application_id,
            template_id=data.template_id,
            resume_id=data.resume_id,
        )

        context = {
            "company_name": application.company_name,
            "position": application.position,
        }

        subject = self.render_template(
            template.subject_template,
            context,
        )

        body = self.render_template(
            template.body_template,
            context,
        )

        email_data = data.model_dump()
        email_data.update(
            {
                "subject": subject,
                "body": body,
                "email_status": EmailStatus.DRAFT,
            }
        )

        email = await self.repository.create(email_data)

        await self.session.commit()
        await self.session.refresh(email)

        return email

    async def get_by_id(self, email_id: int):
        email = await self.repository.get_by_id(email_id)

        if not email:
            raise ValueError("Application email not found")

        return email

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        application_id: int | None = None,
        email_status: EmailStatus | None = None,
    ):
        return await self.repository.get_all(
            offset=offset,
            limit=limit,
            application_id=application_id,
            email_status=email_status,
        )

    async def get_by_application(self, application_id: int):
        application = await self.session.get(Application, application_id)

        if not application:
            raise ValueError("Application not found")

        return await self.repository.get_by_application(application_id)

    async def update(self, email_id: int, data: ApplicationEmailUpdate):
        email = await self.get_by_id(email_id)

        if email.email_status not in (
            EmailStatus.DRAFT,
            EmailStatus.QUEUED,
        ):
            raise ValueError("Only draft or queued emails can be updated")

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return email

        email = await self.repository.update(email, update_data)

        await self.session.commit()
        await self.session.refresh(email)

        return email

    async def schedule(self, email_id: int, scheduled_at: datetime):
        email = await self.get_by_id(email_id)

        if email.email_status != EmailStatus.DRAFT:
            raise ValueError("Only draft emails can be scheduled")

        if scheduled_at.tzinfo is None:
            raise ValueError("scheduled_at must include timezone information")

        if scheduled_at <= datetime.now(timezone.utc):
            raise ValueError("scheduled_at must be in the future")

        email = await self.repository.update(
            email,
            {
                "scheduled_at": scheduled_at,
                "email_status": EmailStatus.QUEUED,
            },
        )

        await self.session.commit()
        await self.session.refresh(email)

        return email

    async def delete(self, email_id: int):
        email = await self.get_by_id(email_id)

        if email.email_status not in (
            EmailStatus.DRAFT,
            EmailStatus.QUEUED,
        ):
            raise ValueError("Only draft or queued emails can be deleted")

        await self.repository.delete(email)
        await self.session.commit()

        return True

    async def send(self, email_id: int):
        email = await self.get_by_id(email_id)

        if email.email_status != EmailStatus.DRAFT:
            raise ValueError("Only draft emails can be sent")

        attachment_path = None

        if email.resume_id is not None:
            resume = await self.session.get(Resume, email.resume_id)

            if not resume:
                raise ValueError("Resume not found")

            attachment_path = Path(resume.file_path)

            if not attachment_path.is_file():
                raise ValueError("Resume file not found")

        # Tandai sedang dikirim.
        email = await self.repository.update(
            email,
            {
                "email_status": EmailStatus.SENDING,
                "error_message": None,
            },
        )
        await self.session.commit()

        try:
            gmail_message_id = await asyncio.to_thread(
                self.email_sender.send_email,
                recipient_email=email.recipient_email,
                subject=email.subject,
                body=email.body,
                attachment_path=attachment_path,
            )

        except Exception as exc:
            await self.repository.update(
                email,
                {
                    "email_status": EmailStatus.FAILED,
                    "error_message": str(exc),
                },
            )
            await self.session.commit()

            raise ValueError("Failed to send email") from exc

        # Gmail berhasil mengirim email.
        email = await self.repository.update(
            email,
            {
                "email_status": EmailStatus.SENT,
                "sent_at": datetime.now(timezone.utc),
                "gmail_message_id": gmail_message_id,
                "error_message": None,
            },
        )

        await self.session.commit()
        await self.session.refresh(email)

        return email
