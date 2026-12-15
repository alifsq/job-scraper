from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.companies.models import Company


class CompanyRepository:
    # Whitelist field yang boleh di-update (hindari setattr liar)
    ALLOWED_UPDATE_FIELDS = {"name", "website", "description"}

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: dict) -> Company:
        company = Company(**data)

        self.session.add(company)
        await self.session.flush()

        return company

    async def get_by_id(self, company_id: int) -> Company | None:
        result = await self.session.execute(
            select(Company).where(Company.id == company_id)
        )

        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Company | None:
        result = await self.session.execute(select(Company).where(Company.name == name))

        return result.scalar_one_or_none()

    async def get_by_website(self, website: str) -> Company | None:
        result = await self.session.execute(
            select(Company).where(Company.website == website)
        )

        return result.scalar_one_or_none()

    async def get_all(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Company]:
        result = await self.session.execute(
            select(Company)
            .order_by(Company.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())

    async def search(
        self,
        query: str,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Company]:
        """Cari berdasarkan nama (case-insensitive, partial match)."""
        result = await self.session.execute(
            select(Company)
            .where(Company.name.ilike(f"%{query}%"))
            .order_by(Company.name.asc())
            .offset(offset)
            .limit(limit)
        )

        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self.session.execute(select(func.count()).select_from(Company))

        return result.scalar_one()

    async def update(self, company: Company, data: dict) -> Company:
        for key, value in data.items():
            if key not in self.ALLOWED_UPDATE_FIELDS:
                continue
            setattr(company, key, value)

        await self.session.flush()

        return company

    async def delete(self, company: Company) -> None:
        await self.session.delete(company)
        await self.session.flush()
