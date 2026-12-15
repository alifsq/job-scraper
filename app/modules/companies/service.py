from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.modules.companies.exceptions import (
    CompanyAlreadyExistsError,
    CompanyNotFoundError,
)
from app.modules.companies.models import Company
from app.modules.companies.repository import CompanyRepository
from app.modules.companies.schemas import CompanyCreate, CompanyUpdate


class CompanyService:
    def __init__(
        self,
        repository: CompanyRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session
        self.repo = repository

    # ---------- READ ----------

    async def get_by_id(self, company_id: int) -> Company:
        company = await self.repo.get_by_id(company_id)
        if not company:
            raise CompanyNotFoundError(
                f"Company dengan id {company_id} tidak ditemukan"
            )
        return company

    async def list_companies(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Company], int]:
        """Return (items, total) untuk pagination."""
        items = await self.repo.get_all(offset=offset, limit=limit)
        total = await self.repo.count()
        return items, total

    async def get_all(
        self,
        page: int = 1,
        per_page: int = 20,
    ) -> dict:
        offset = (page - 1) * per_page
        items, total = await self.list_companies(offset=offset, limit=per_page)
        return {
            "items": items,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }

    async def search_companies(
        self,
        query: str,
        offset: int = 0,
        limit: int = 20,
    ) -> list[Company]:
        return await self.repo.search(query, offset=offset, limit=limit)

    # ---------- CREATE ----------

    async def create_company(self, data: CompanyCreate) -> Company:
        website = str(data.website) if data.website else None

        # Cek duplikat berdasarkan nama
        existing = await self.repo.get_by_name(data.name)
        if existing:
            raise CompanyAlreadyExistsError(
                f"Company dengan nama '{data.name}' sudah ada"
            )

        # Cek duplikat berdasarkan website (kalau diisi)
        if website:
            existing = await self.repo.get_by_website(website)
            if existing:
                raise CompanyAlreadyExistsError(
                    f"Company dengan website '{website}' sudah ada"
                )

        try:
            payload = data.model_dump()
            payload["website"] = website
            company = await self.repo.create(payload)
            await self.session.commit()
            await self.session.refresh(company)
            return company
        except IntegrityError:
            await self.session.rollback()
            raise CompanyAlreadyExistsError("Gagal membuat company: data duplikat")

    async def create(self, data: CompanyCreate) -> Company:
        return await self.create_company(data)

    async def get_or_create(
        self,
        name: str,
        website: str | None = None,
        description: str | None = None,
    ) -> Company:
        """Dipakai scraper: ambil company kalau ada, buat kalau belum."""
        existing = await self.repo.get_by_name(name)
        if existing:
            return existing

        if website:
            existing = await self.repo.get_by_website(website)
            if existing:
                return existing

        try:
            company = await self.repo.create(
                {
                    "name": name,
                    "website": website,
                    "description": description,
                }
            )
            await self.session.commit()
            await self.session.refresh(company)
            return company
        except IntegrityError:
            await self.session.rollback()
            # Race condition: company dibuat oleh proses lain di antara cek & insert
            existing = await self.repo.get_by_name(name)
            if existing:
                return existing
            raise

    # ---------- UPDATE ----------

    async def update_company(
        self,
        company_id: int,
        data: CompanyUpdate,
    ) -> Company:
        company = await self.get_by_id(company_id)

        update_data = data.model_dump(exclude_unset=True)
        if update_data.get("website") is not None:
            update_data["website"] = str(update_data["website"])

        # Kalau nama diubah, pastikan tidak bentrok dengan company lain
        if "name" in update_data and update_data["name"] != company.name:
            existing = await self.repo.get_by_name(update_data["name"])
            if existing:
                raise CompanyAlreadyExistsError(
                    f"Company dengan nama '{update_data['name']}' sudah ada"
                )

        # Kalau website diubah, pastikan tidak bentrok
        if "website" in update_data and update_data["website"]:
            existing = await self.repo.get_by_website(update_data["website"])
            if existing and existing.id != company_id:
                raise CompanyAlreadyExistsError(
                    f"Company dengan website '{update_data['website']}' sudah ada"
                )

        try:
            company = await self.repo.update(company, update_data)
            await self.session.commit()
            await self.session.refresh(company)
            return company
        except IntegrityError:
            await self.session.rollback()
            raise CompanyAlreadyExistsError("Gagal update company: data duplikat")

    async def update(
        self,
        company_id: int,
        data: CompanyUpdate,
    ) -> Company:
        return await self.update_company(company_id, data)

    # ---------- DELETE ----------

    async def delete_company(self, company_id: int) -> None:
        company = await self.get_by_id(company_id)

        try:
            await self.repo.delete(company)
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback()
            raise ValueError(
                "Company tidak bisa dihapus karena masih terkait dengan data lain"
            )

    async def delete(self, company_id: int) -> None:
        await self.delete_company(company_id)
