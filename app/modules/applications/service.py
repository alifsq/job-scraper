from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.applications.models import (
    Application,
    ApplicationStatus,
    RejectionReason,
)
from app.modules.applications.repository import ApplicationRepository
from app.modules.applications.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatusUpdate,
)


class ApplicationService:
    def __init__(
        self,
        repository: ApplicationRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session

    # ---------- CREATE ----------

    async def create(
        self,
        data: ApplicationCreate,
    ) -> Application:
        application = await self.repository.create(data.model_dump())

        await self.session.commit()
        await self.session.refresh(application)

        return application

    # ---------- READ ----------

    async def get_by_id(
        self,
        application_id: int,
    ) -> Application:
        application = await self.repository.get_by_id(application_id)

        if not application:
            raise ValueError("Application not found")

        return application

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        status: ApplicationStatus | None = None,
    ) -> list[Application]:
        return await self.repository.get_all(
            offset=offset,
            limit=limit,
            status=status,
        )

    async def get_by_status(
        self,
        status: ApplicationStatus,
    ) -> list[Application]:
        return await self.repository.get_by_status(status)

    # ---------- UPDATE ----------

    async def update(
        self,
        application_id: int,
        data: ApplicationUpdate,
    ) -> Application:
        application = await self.get_by_id(application_id)

        update_data = data.model_dump(exclude_unset=True)

        await self.repository.update(
            application,
            update_data,
        )

        await self.session.commit()
        await self.session.refresh(application)

        return application

    # ---------- KANBAN STATUS ----------

    async def update_status(
        self,
        application_id: int,
        data: ApplicationStatusUpdate,
    ) -> Application:
        application = await self.get_by_id(application_id)

        new_status = data.application_status
        now = datetime.now(timezone.utc)

        if new_status == ApplicationStatus.APPLIED:
            wait_days = data.response_wait_days

            if wait_days is None:
                raise ValueError("Response wait duration is required")

            application.applied_at = now
            application.response_wait_days = wait_days
            application.response_deadline_at = now + timedelta(days=wait_days)
            application.rejection_reason = None

        else:
            application.response_deadline_at = None

            if new_status == ApplicationStatus.REJECTED:
                application.rejection_reason = RejectionReason.COMPANY_REJECTED
            else:
                application.rejection_reason = None

        application.application_status = new_status

        await self.session.commit()
        await self.session.refresh(application)

        return application

    # ---------- AUTO REJECTION ----------

    async def reject_expired_applications(self) -> int:
        now = datetime.now(timezone.utc)

        applications = await self.repository.get_expired_applications()

        rejected_count = 0

        for application in applications:
            deadline = application.response_deadline_at

            if deadline is None:
                continue

            if deadline <= now:
                application.application_status = ApplicationStatus.REJECTED
                application.rejection_reason = RejectionReason.NO_RESPONSE
                application.response_deadline_at = None

                rejected_count += 1

        if rejected_count:
            await self.session.commit()

        return rejected_count

    # ---------- DELETE ----------

    async def delete(
        self,
        application_id: int,
    ) -> None:
        application = await self.get_by_id(application_id)

        await self.repository.delete(application)

        await self.session.commit()
