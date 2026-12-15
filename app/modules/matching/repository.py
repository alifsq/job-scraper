from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.jobs.models import Job
from app.modules.skills.models import UserSkill, JobSkill


class MatchingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- USER SKILLS ----------

    async def get_user_skills(self):
        result = await self.session.execute(
            select(UserSkill).options(selectinload(UserSkill.skill))
        )

        return [user_skill.skill for user_skill in result.scalars().all()]

    # ---------- JOB SKILLS ----------

    async def get_job_skills(self, job_id: int):
        result = await self.session.execute(
            select(JobSkill)
            .options(selectinload(JobSkill.skill))
            .where(JobSkill.job_id == job_id)
        )

        return [job_skill.skill for job_skill in result.scalars().all()]

    # ---------- JOBS ----------

    async def get_job_by_id(self, job_id: int):
        result = await self.session.execute(
            select(Job).options(selectinload(Job.company)).where(Job.id == job_id)
        )

        return result.scalar_one_or_none()

    async def get_all_jobs(
        self,
        offset: int = 0,
        limit: int = 20,
    ):
        result = await self.session.execute(
            select(Job)
            .options(selectinload(Job.company))
            .order_by(Job.published_at.desc().nullslast())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())

    async def count_jobs(self) -> int:
        from sqlalchemy import func

        result = await self.session.execute(select(func.count()).select_from(Job))

        return result.scalar_one()
