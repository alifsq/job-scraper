from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.skills.models import Skill, UserSkill, JobSkill


class SkillRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- SKILL ----------

    async def create(self, data: dict) -> Skill:
        skill = Skill(**data)
        self.session.add(skill)
        await self.session.flush()
        return skill

    async def get_by_id(self, skill_id: int) -> Skill | None:
        result = await self.session.execute(select(Skill).where(Skill.id == skill_id))
        return result.scalar_one_or_none()

    async def get_by_name(self, normalized_name: str) -> Skill | None:
        result = await self.session.execute(
            select(Skill).where(Skill.normalized_name == normalized_name)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Skill]:
        result = await self.session.execute(
            select(Skill).order_by(Skill.name.asc()).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(Skill))
        return result.scalar_one()

    async def update(self, skill: Skill, data: dict) -> Skill:
        for key, value in data.items():
            setattr(skill, key, value)

        await self.session.flush()
        return skill

    async def delete(self, skill: Skill) -> None:
        await self.session.delete(skill)
        await self.session.flush()

    # ---------- USER SKILLS ----------

    async def get_user_skill(
        self,
        skill_id: int,
    ) -> UserSkill | None:
        result = await self.session.execute(
            select(UserSkill).where(UserSkill.skill_id == skill_id)
        )
        return result.scalar_one_or_none()
    async def get_user_skills(self):
        result = await self.session.execute(
            select(UserSkill)
            .options(selectinload(UserSkill.skill))
            .order_by(UserSkill.id.asc())
    )

        return result.scalars().all()

    async def add_user_skill(self, skill_id: int) -> UserSkill:
        user_skill = UserSkill(skill_id=skill_id)

        self.session.add(user_skill)
        await self.session.flush()

        result = await self.session.execute(
            select(UserSkill)
            .options(selectinload(UserSkill.skill))
            .where(UserSkill.id == user_skill.id)
        )
        return result.scalar_one()

    async def remove_user_skill(self, skill_id: int) -> None:
        result = await self.session.execute(
            select(UserSkill).where(UserSkill.skill_id == skill_id)
        )
        user_skill = result.scalar_one_or_none()

        if user_skill:
            await self.session.delete(user_skill)
            await self.session.flush()

    # ---------- JOB SKILLS ----------
    async def get_job_skill(
        self,
        job_id: int,
        skill_id: int,
    ) -> JobSkill | None:
        result = await self.session.execute(
            select(JobSkill).where(
                JobSkill.job_id == job_id,
                JobSkill.skill_id == skill_id,
            )
        )

        return result.scalar_one_or_none()
    async def get_job_skills(
    self,
    job_id: int,
) -> list[JobSkill]:
        result = await self.session.execute(
            select(JobSkill)
            .options(selectinload(JobSkill.skill))
            .where(JobSkill.job_id == job_id)
            .order_by(JobSkill.id.asc())
        )

        return list(result.scalars().all())
    
    async def add_job_skill(
        self,
        job_id: int,
        skill_id: int,
    ) -> JobSkill:
        job_skill = JobSkill(
            job_id=job_id,
            skill_id=skill_id,
        )
        self.session.add(job_skill)
        await self.session.flush()
        return job_skill

    async def remove_job_skill(
        self,
        job_id: int,
        skill_id: int,
    ) -> None:
        result = await self.session.execute(
            select(JobSkill).where(
                JobSkill.job_id == job_id,
                JobSkill.skill_id == skill_id,
            )
        )
        job_skill = result.scalar_one_or_none()

        if job_skill:
            await self.session.delete(job_skill)
            await self.session.flush()
