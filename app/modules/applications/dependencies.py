from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.applications.repository import ApplicationRepository
from app.modules.applications.service import ApplicationService


def get_application_repository(
    session: AsyncSession = Depends(get_db),
) -> ApplicationRepository:
    return ApplicationRepository(session)


def get_application_service(
    session: AsyncSession = Depends(get_db),
    repository: ApplicationRepository = Depends(get_application_repository),
) -> ApplicationService:
    return ApplicationService(
        repository=repository,
        session=session,
    )
