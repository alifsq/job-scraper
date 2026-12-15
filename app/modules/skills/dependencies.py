
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db
from app.modules.jobs.repository import JobRepository
from app.modules.skills.repository import SkillRepository
from app.modules.skills.service import SkillService


def get_skill_service(
    session: AsyncSession = Depends(get_db),
) -> SkillService:
    skill_repository = SkillRepository(session)
    job_repository = JobRepository(session)

    return SkillService(
        repository=skill_repository,
        job_repository=job_repository,
        session=session,
    )
