from decimal import Decimal
from sqlalchemy import func, select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.jobs.models import Job


class JobRepository:
    ALLOWED_UPDATE_FIELDS = {
        "company_id",
        "title",
        "description",
        "location",
        "employment_type",
        "experience_level",
        "salary_min",
        "salary_max",
        "salary_currency",
        "published_at",
    }

    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- CREATE ----------
    async def create(self, data: dict) -> Job:
        job = Job(**data)

        self.session.add(job)
        await self.session.flush()

        return job

    # ---------- READ ----------
    async def get_by_id(self, job_id: int) -> Job | None:
        result = await self.session.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def get_by_source_url(
        self,
        source_id: int,
        original_url: str,
    ) -> Job | None:
        """Lookup by unique constraint (source_id, original_url)."""
        result = await self.session.execute(
            select(Job).where(
                Job.source_id == source_id,
                Job.original_url == original_url,
            )
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Job]:
        result = await self.session.execute(
            select(Job)
            .order_by(Job.scraped_at.desc(), Job.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_source(
        self,
        source_id: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Job]:
        result = await self.session.execute(
            select(Job)
            .where(Job.source_id == source_id)
            .order_by(Job.scraped_at.desc(), Job.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_company(
        self,
        company_id: int,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Job]:
        result = await self.session.execute(
            select(Job)
            .where(Job.company_id == company_id)
            .order_by(Job.scraped_at.desc(), Job.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def search(
        self,
        *,
        keyword: str | None = None,
        location: str | None = None,
        employment_type: str | None = None,
        experience_level: str | None = None,
        source_id: int | None = None,
        company_id: int | None = None,
        salary_min: Decimal | None = None,
        salary_currency: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Job]:
        """Pencarian multi-filter. Semua parameter opsional."""
        conditions = []

        if keyword:
            like = f"%{keyword}%"
            conditions.append(
                or_(
                    Job.title.ilike(like),
                    Job.description.ilike(like),
                )
            )
        if location:
            conditions.append(Job.location.ilike(f"%{location}%"))
        if employment_type:
            conditions.append(Job.employment_type == employment_type)
        if experience_level:
            conditions.append(Job.experience_level == experience_level)
        if source_id is not None:
            conditions.append(Job.source_id == source_id)
        if company_id is not None:
            conditions.append(Job.company_id == company_id)
        if salary_min is not None:
            conditions.append(Job.salary_min >= salary_min)
        if salary_currency:
            conditions.append(Job.salary_currency == salary_currency)

        stmt = select(Job)
        if conditions:
            stmt = stmt.where(and_(*conditions))

        stmt = (
            stmt.order_by(Job.scraped_at.desc(), Job.id.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count(
        self,
        source_id: int | None = None,
        company_id: int | None = None,
    ) -> int:
        stmt = select(func.count()).select_from(Job)

        if source_id is not None:
            stmt = stmt.where(Job.source_id == source_id)
        if company_id is not None:
            stmt = stmt.where(Job.company_id == company_id)

        result = await self.session.execute(stmt)
        return result.scalar_one()

    # ---------- UPDATE ----------
    async def update(self, job: Job, data: dict) -> Job:
        for key, value in data.items():
            if key not in self.ALLOWED_UPDATE_FIELDS:
                continue
            setattr(job, key, value)

        await self.session.flush()
        return job

    # ---------- DELETE ----------
    async def delete(self, job: Job) -> None:
        await self.session.delete(job)
        await self.session.flush()
