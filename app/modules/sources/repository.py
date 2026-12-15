from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.sources.models import JobSource


class JobSourceRepository:
    ALLOWED_UPDATE_FIELDS = {"name", "source_type", "base_url", "is_active"}

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: dict) -> JobSource:
        source = JobSource(**data)

        self.session.add(source)
        await self.session.flush()

        return source

    async def get_by_id(self, source_id: int) -> JobSource | None:
        result = await self.session.execute(
            select(JobSource).where(JobSource.id == source_id)
        )

        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> JobSource | None:
        result = await self.session.execute(
            select(JobSource).where(JobSource.name == name)
        )

        return result.scalar_one_or_none()

    async def get_by_type(self, source_type: str) -> list[JobSource]:
        result = await self.session.execute(
            select(JobSource)
            .where(JobSource.source_type == source_type)
            .order_by(JobSource.name.asc())
        )

        return list(result.scalars().all())

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        active_only: bool = False,
    ) -> list[JobSource]:
        stmt = select(JobSource).order_by(JobSource.created_at.desc())

        if active_only:
            stmt = stmt.where(JobSource.is_active.is_(True))

        stmt = stmt.offset(offset).limit(limit)

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_active(self) -> list[JobSource]:
        """Ambil semua source aktif — dipakai scheduler scraper."""
        result = await self.session.execute(
            select(JobSource)
            .where(JobSource.is_active.is_(True))
            .order_by(JobSource.name.asc())
        )

        return list(result.scalars().all())

    async def count(self, active_only: bool = False) -> int:
        stmt = select(func.count()).select_from(JobSource)

        if active_only:
            stmt = stmt.where(JobSource.is_active.is_(True))

        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def update(self, source: JobSource, data: dict) -> JobSource:
        for key, value in data.items():
            if key not in self.ALLOWED_UPDATE_FIELDS:
                continue
            setattr(source, key, value)

        await self.session.flush()

        return source

    async def activate(self, source: JobSource) -> JobSource:
        source.is_active = True
        await self.session.flush()
        return source

    async def deactivate(self, source: JobSource) -> JobSource:
        source.is_active = False
        await self.session.flush()
        return source

    async def delete(self, source: JobSource) -> None:
        """Hapus source. Akan raise IntegrityError jika masih ada jobs terkait
        (FK jobs.source_id ON DELETE RESTRICT)."""
        await self.session.delete(source)
        await self.session.flush()
