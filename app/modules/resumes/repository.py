from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.resumes.models import Resume


class ResumeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- CREATE ----------

    async def create(self, data: dict) -> Resume:
        resume = Resume(**data)

        self.session.add(resume)
        await self.session.flush()

        return resume

    # ---------- READ ----------

    async def get_by_id(self, resume_id: int) -> Resume | None:
        result = await self.session.execute(
            select(Resume).where(Resume.id == resume_id)
        )

        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Resume]:
        result = await self.session.execute(
            select(Resume)
            .order_by(Resume.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())

    async def get_primary(self) -> Resume | None:
        result = await self.session.execute(
            select(Resume).where(Resume.is_primary.is_(True))
        )

        return result.scalar_one_or_none()

    async def count(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(Resume))

        return result.scalar_one()

    # ---------- UPDATE ----------

    async def update(
        self,
        resume: Resume,
        data: dict,
    ) -> Resume:
        for key, value in data.items():
            setattr(resume, key, value)

        await self.session.flush()

        return resume

    async def set_primary(self, resume: Resume) -> Resume:
        resume.is_primary = True

        await self.session.flush()

        return resume

    async def clear_primary(self) -> None:
        await self.session.execute(
            Resume.__table__.update()
            .where(Resume.is_primary.is_(True))
            .values(is_primary=False)
        )

        await self.session.flush()

    # ---------- DELETE ----------

    async def delete(self, resume: Resume) -> None:
        await self.session.delete(resume)
        await self.session.flush()
