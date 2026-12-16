from fastapi import HTTPException, status

from app.modules.email_templates.models import EmailTemplate
from app.modules.email_templates.schemas import (
    EmailTemplateCreate,
    EmailTemplateUpdate,
)
from app.modules.email_templates.service import EmailTemplateService


class EmailTemplateHandler:
    def __init__(self, service: EmailTemplateService):
        self.service = service

    async def create(
        self,
        data: EmailTemplateCreate,
    ) -> EmailTemplate:
        return await self.service.create(data)

    async def get_by_id(
        self,
        template_id: int,
    ) -> EmailTemplate:
        try:
            return await self.service.get_by_id(template_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        active_only: bool = False,
    ) -> list[EmailTemplate]:
        return await self.service.get_all(
            offset=offset,
            limit=limit,
            active_only=active_only,
        )

    async def get_by_position(
        self,
        position: str,
    ) -> list[EmailTemplate]:
        return await self.service.get_by_position(position)

    async def update(
        self,
        template_id: int,
        data: EmailTemplateUpdate,
    ) -> EmailTemplate:
        try:
            return await self.service.update(template_id, data)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

    async def delete(
        self,
        template_id: int,
    ) -> None:
        try:
            await self.service.delete(template_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc
