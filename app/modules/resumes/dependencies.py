from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db
from app.modules.resumes.repository import ResumeRepository
from app.modules.resumes.service import ResumeService


def get_resume_service(
    session: AsyncSession = Depends(get_db),
) -> ResumeService:
    repository = ResumeRepository(session)

    return ResumeService(
        repository=repository,
        session=session,
    )
