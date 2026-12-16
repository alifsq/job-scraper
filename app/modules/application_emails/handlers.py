from datetime import datetime

from fastapi import HTTPException, status

from app.modules.application_emails.models import (
    ApplicationEmail,
    EmailStatus,
)
from app.modules.application_emails.schemas import (
    ApplicationEmailCreate,
    ApplicationEmailUpdate,
)
from app.modules.application_emails.service import ApplicationEmailService


class ApplicationEmailHandler:
    def __init__(self, service: ApplicationEmailService):
        self.service = service

    @staticmethod
    def handle_value_error(exc: ValueError) -> HTTPException:
        message = str(exc)

        error_status = (
            status.HTTP_404_NOT_FOUND
            if "not found" in message.lower()
            else status.HTTP_400_BAD_REQUEST
        )

        return HTTPException(
            status_code=error_status,
            detail=message,
        )

    async def create(
        self,
        data: ApplicationEmailCreate,
    ) -> ApplicationEmail:
        try:
            return await self.service.create(data)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc

    async def get_by_id(
        self,
        email_id: int,
    ) -> ApplicationEmail:
        try:
            return await self.service.get_by_id(email_id)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        application_id: int | None = None,
        email_status: EmailStatus | None = None,
    ) -> list[ApplicationEmail]:
        return await self.service.get_all(
            offset=offset,
            limit=limit,
            application_id=application_id,
            email_status=email_status,
        )

    async def get_by_application(
        self,
        application_id: int,
    ) -> list[ApplicationEmail]:
        try:
            return await self.service.get_by_application(application_id)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc

    async def update(
        self,
        email_id: int,
        data: ApplicationEmailUpdate,
    ) -> ApplicationEmail:
        try:
            return await self.service.update(email_id, data)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc

    async def delete(self, email_id: int) -> None:
        try:
            await self.service.delete(email_id)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc

    async def schedule(
        self,
        email_id: int,
        scheduled_at: datetime,
    ) -> ApplicationEmail:
        try:
            return await self.service.schedule(
                email_id,
                scheduled_at,
            )
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc
        
    async def send(self, email_id: int) -> ApplicationEmail:
        try:
            return await self.service.send(email_id)
        except ValueError as exc:
            raise self.handle_value_error(exc) from exc