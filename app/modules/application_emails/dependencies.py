from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.application_emails.repository import ApplicationEmailRepository
from app.modules.application_emails.service import ApplicationEmailService


def get_application_email_repository(
    session: AsyncSession = Depends(get_db),
) -> ApplicationEmailRepository:
    return ApplicationEmailRepository(session)


def get_application_email_service(
    session: AsyncSession = Depends(get_db),
    repository: ApplicationEmailRepository = Depends(get_application_email_repository),
) -> ApplicationEmailService:
    return ApplicationEmailService(
        repository=repository,
        session=session,
    )
