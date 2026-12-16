from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.application_emails.models import (
    ApplicationEmail,
    EmailStatus,
)


class ApplicationEmailRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: dict) -> ApplicationEmail:
        email = ApplicationEmail(**data)

        self.session.add(email)
        await self.session.flush()
        await self.session.refresh(email)

        return email

    async def get_by_id(
        self,
        email_id: int,
    ) -> ApplicationEmail | None:
        result = await self.session.execute(
            select(ApplicationEmail).where(ApplicationEmail.id == email_id)
        )

        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        application_id: int | None = None,
        email_status: EmailStatus | None = None,
    ) -> list[ApplicationEmail]:
        query = select(ApplicationEmail)

        if application_id is not None:
            query = query.where(ApplicationEmail.application_id == application_id)

        if email_status is not None:
            query = query.where(ApplicationEmail.email_status == email_status)

        query = (
            query.order_by(ApplicationEmail.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)

        return list(result.scalars().all())

    async def get_by_application(
        self,
        application_id: int,
    ) -> list[ApplicationEmail]:
        result = await self.session.execute(
            select(ApplicationEmail)
            .where(ApplicationEmail.application_id == application_id)
            .order_by(ApplicationEmail.created_at.desc())
        )

        return list(result.scalars().all())

    async def get_scheduled_emails(self) -> list[ApplicationEmail]:
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc)

        result = await self.session.execute(
            select(ApplicationEmail).where(
                ApplicationEmail.email_status == EmailStatus.QUEUED,
                ApplicationEmail.scheduled_at.is_not(None),
                ApplicationEmail.scheduled_at <= now,
            )
        )

        return list(result.scalars().all())

    async def update(
        self,
        email: ApplicationEmail,
        data: dict,
    ) -> ApplicationEmail:
        for key, value in data.items():
            setattr(email, key, value)

        await self.session.flush()
        await self.session.refresh(email)

        return email

    async def delete(self, email: ApplicationEmail) -> None:
        await self.session.delete(email)
        await self.session.flush()
