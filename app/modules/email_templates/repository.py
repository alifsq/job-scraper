
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.email_templates.models import EmailTemplate


class EmailTemplateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ---------- CREATE ----------

    async def create(self, data: dict) -> EmailTemplate:
        template = EmailTemplate(**data)

        self.session.add(template)
        await self.session.flush()
        await self.session.refresh(template)

        return template

    # ---------- READ ----------

    async def get_by_id(
        self,
        template_id: int,
    ) -> EmailTemplate | None:
        result = await self.session.execute(
            select(EmailTemplate).where(
                EmailTemplate.id == template_id
            )
        )

        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
        active_only: bool = False,
    ) -> list[EmailTemplate]:
        query = select(EmailTemplate)

        if active_only:
            query = query.where(
                EmailTemplate.is_active.is_(True)
            )

        query = (
            query
            .order_by(EmailTemplate.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.execute(query)

        return list(result.scalars().all())

    async def get_by_position(
        self,
        position: str,
    ) -> list[EmailTemplate]:
        result = await self.session.execute(
            select(EmailTemplate).where(
                EmailTemplate.position.ilike(position),
                EmailTemplate.is_active.is_(True),
            )
        )

        return list(result.scalars().all())

    # ---------- UPDATE ----------

    async def update(
        self,
        template: EmailTemplate,
        data: dict,
    ) -> EmailTemplate:
        for key, value in data.items():
            setattr(template, key, value)

        await self.session.flush()
        await self.session.refresh(template)

        return template

    # ---------- DELETE ----------

    async def delete(self, template: EmailTemplate) -> None:
        await self.session.delete(template)
        await self.session.flush()
