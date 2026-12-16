from fastapi import HTTPException, status

from app.modules.applications.models import ApplicationStatus
from app.modules.applications.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatusUpdate,
)
from app.modules.applications.service import ApplicationService


class ApplicationHandler:
    def __init__(self, service: ApplicationService):
        self.service = service

    # ---------- CREATE ----------

    async def create(self, data: ApplicationCreate):
        try:
            return await self.service.create(data)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )

    # ---------- READ ----------

    async def get_by_id(self, application_id: int):
        try:
            return await self.service.get_by_id(application_id)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        application_status: ApplicationStatus | None = None,
    ):
        return await self.service.get_all(
            offset=offset,
            limit=limit,
            status=application_status,
        )

    async def get_by_status(self, application_status: ApplicationStatus):
        return await self.service.get_by_status(application_status)

    # ---------- UPDATE ----------

    async def update(
        self,
        application_id: int,
        data: ApplicationUpdate,
    ):
        try:
            return await self.service.update(
                application_id,
                data,
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    # ---------- KANBAN STATUS ----------

    async def update_status(
        self,
        application_id: int,
        data: ApplicationStatusUpdate,
    ):
        try:
            return await self.service.update_status(
                application_id,
                data,
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )

    # ---------- DELETE ----------

    async def delete(self, application_id: int):
        try:
            await self.service.delete(application_id)

            return {"message": "Application deleted successfully"}

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )
