from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.jobs.exceptions import JobAlreadyExistsError, JobNotFoundError
from app.modules.jobs.models import Job
from app.modules.jobs.repository import JobRepository
from app.modules.jobs.schemas import JobCreate, JobUpdate



class JobService:
    def __init__(
        self,
        repository: JobRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session

    async def create(self, data: JobCreate) -> Job:
        payload = data.model_dump()
        payload["original_url"] = str(data.original_url)

        existing = await self.repository.get_by_source_url(
            source_id=data.source_id,
            original_url=payload["original_url"],
        )

        if existing:
            raise JobAlreadyExistsError("Job already exists")

        try:
            job = await self.repository.create(payload)
            await self.session.commit()
            return job
        except Exception:
            await self.session.rollback()
            raise

    async def get_by_id(self, job_id: int) -> Job:
        job = await self.repository.get_by_id(job_id)

        if not job:
            raise JobNotFoundError("Job not found")

        return job

    async def get_all(
        self,
        page: int = 1,
        per_page: int = 20,
    ) -> dict:
        offset = (page - 1) * per_page

        items = await self.repository.get_all(
            offset=offset,
            limit=per_page,
        )

        total = await self.repository.count()

        return {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }

    async def update(
        self,
        job_id: int,
        data: JobUpdate,
    ) -> Job:
        job = await self.get_by_id(job_id)

        payload = data.model_dump(exclude_unset=True)

        if "original_url" in payload and payload["original_url"]:
            payload["original_url"] = str(payload["original_url"])

        # Validate salary range using existing values
        salary_min = payload.get("salary_min", job.salary_min)
        salary_max = payload.get("salary_max", job.salary_max)

        if (
            salary_min is not None
            and salary_max is not None
            and salary_min > salary_max
        ):
            raise ValueError("salary_min cannot exceed salary_max")

        try:
            updated_job = await self.repository.update(
                job,
                payload,
            )

            await self.session.commit()
            return updated_job
        except Exception:
            await self.session.rollback()
            raise

    async def delete(self, job_id: int) -> None:
        job = await self.get_by_id(job_id)

        try:
            await self.repository.delete(job)
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise
