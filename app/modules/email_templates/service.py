from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.email_templates.models import EmailTemplate
from app.modules.email_templates.repository import EmailTemplateRepository
from app.modules.email_templates.schemas import (
    EmailTemplateCreate,
    EmailTemplateUpdate,
)


class EmailTemplateService:
    def __init__(
        self,
        repository: EmailTemplateRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session

    async def create(
        self,
        data: EmailTemplateCreate,
    ) -> EmailTemplate:
        template = await self.repository.create(data.model_dump())

        await self.session.commit()
        await self.session.refresh(template)

        return template

    async def get_by_id(
        self,
        template_id: int,
    ) -> EmailTemplate:
        template = await self.repository.get_by_id(template_id)

        if template is None:
            raise ValueError("Email template not found")

        return template

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        active_only: bool = False,
    ) -> list[EmailTemplate]:
        return await self.repository.get_all(
            offset=offset,
            limit=limit,
            active_only=active_only,
        )

    async def get_by_position(
        self,
        position: str,
    ) -> list[EmailTemplate]:
        return await self.repository.get_by_position(position)

    async def update(
        self,
        template_id: int,
        data: EmailTemplateUpdate,
    ) -> EmailTemplate:
        template = await self.get_by_id(template_id)

        update_data = data.model_dump(
            exclude_unset=True,
        )

        if not update_data:
            raise ValueError("No fields provided for update")

        updated_template = await self.repository.update(
            template=template,
            data=update_data,
        )

        await self.session.commit()
        await self.session.refresh(updated_template)

        return updated_template

    async def delete(
        self,
        template_id: int,
    ) -> None:
        template = await self.get_by_id(template_id)

        await self.repository.delete(template)
        await self.session.commit()
