
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.email_templates.repository import EmailTemplateRepository
from app.modules.email_templates.service import EmailTemplateService


def get_email_template_repository(
    session: AsyncSession = Depends(get_db),
) -> EmailTemplateRepository:
    return EmailTemplateRepository(session)


def get_email_template_service(
    session: AsyncSession = Depends(get_db),
    repository: EmailTemplateRepository = Depends(
        get_email_template_repository
    ),
) -> EmailTemplateService:
    return EmailTemplateService(
        repository=repository,
        session=session,
    )
