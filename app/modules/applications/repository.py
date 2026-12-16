from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.modules.applications.models import (
    Application,
    ApplicationStatus,
)


class ApplicationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- CREATE ----------

    async def create(self, data: dict) -> Application:
        application = Application(**data)

        self.session.add(application)
        await self.session.flush()
        await self.session.refresh(application)

        return application

    # ---------- READ ----------

    async def get_by_id(self, application_id: int) -> Application | None:
        result = await self.session.execute(
            select(Application).where(Application.id == application_id)
        )

        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        status: ApplicationStatus | None = None,
    ) -> list[Application]:
        query = select(Application)

        if status is not None:
            query = query.where(Application.application_status == status)

        query = (
            query.order_by(Application.created_at.desc()).offset(offset).limit(limit)
        )

        result = await self.session.execute(query)

        return list(result.scalars().all())

    async def get_by_status(
        self,
        status: ApplicationStatus,
    ) -> list[Application]:
        result = await self.session.execute(
            select(Application)
            .where(Application.application_status == status)
            .order_by(Application.created_at.desc())
        )

        return list(result.scalars().all())

    async def get_expired_applications(self) -> list[Application]:
        now = datetime.now(timezone.utc)
        result = await self.session.execute(
            select(Application).where(
                Application.application_status == ApplicationStatus.APPLIED,
                Application.response_deadline_at.is_not(None),
                Application.response_deadline_at <= now
            )
        )

        return list(result.scalars().all())

    # ---------- UPDATE ----------

    async def update(
        self,
        application: Application,
        data: dict,
    ) -> Application:
        for key, value in data.items():
            setattr(application, key, value)

        await self.session.flush()
        await self.session.refresh(application)

        return application

    # ---------- DELETE ----------

    async def delete(self, application: Application) -> None:
        await self.session.delete(application)
        await self.session.flush()
