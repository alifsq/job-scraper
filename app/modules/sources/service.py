
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.modules.sources.models import JobSource
from app.modules.sources.repository import JobSourceRepository
from app.modules.sources.schemas import JobSourceCreate, JobSourceUpdate


class JobSourceService:
    def __init__(
        self,
        repository: JobSourceRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session

    # ---------- READ ----------

    async def get_by_id(self, source_id: int) -> JobSource:
        source = await self.repository.get_by_id(source_id)

        if not source:
            raise ValueError(
                f"Job source dengan id {source_id} tidak ditemukan"
            )

        return source

    async def get_by_name(self, name: str) -> JobSource | None:
        return await self.repository.get_by_name(name)

    async def list_sources(
        self,
        offset: int = 0,
        limit: int = 20,
        active_only: bool = False,
    ) -> tuple[list[JobSource], int]:
        """Return (items, total) untuk pagination."""
        items = await self.repository.get_all(
            offset=offset,
            limit=limit,
            active_only=active_only,
        )

        total = await self.repository.count(active_only=active_only)

        return items, total

    async def get_active_sources(self) -> list[JobSource]:
        """Dipakai scheduler: ambil semua source yang aktif."""
        return await self.repository.get_active()

    # ---------- CREATE ----------

    async def create_source(self, data: JobSourceCreate) -> JobSource:
        existing = await self.repository.get_by_name(data.name)

        if existing:
            raise ValueError(
                f"Job source dengan nama '{data.name}' sudah ada"
            )

        try:
            payload = data.model_dump()

            if payload.get("base_url") is not None:
                payload["base_url"] = str(payload["base_url"])

            source = await self.repository.create(payload)

            await self.session.commit()
            await self.session.refresh(source)

            return source

        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Gagal membuat job source: data duplikat")

    # ---------- UPDATE ----------

    async def update_source(
        self,
        source_id: int,
        data: JobSourceUpdate,
    ) -> JobSource:
        source = await self.get_by_id(source_id)

        update_data = data.model_dump(exclude_unset=True)

        if (
            "base_url" in update_data
            and update_data["base_url"] is not None
        ):
            update_data["base_url"] = str(update_data["base_url"])

        if (
            "name" in update_data
            and update_data["name"] != source.name
        ):
            existing = await self.repository.get_by_name(
                update_data["name"]
            )

            if existing:
                raise ValueError(
                    f"Job source dengan nama "
                    f"'{update_data['name']}' sudah ada"
                )

        try:
            source = await self.repository.update(
                source,
                update_data,
            )

            await self.session.commit()
            await self.session.refresh(source)

            return source

        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Gagal update job source: data duplikat")

    # ---------- ACTIVATE / DEACTIVATE ----------

    async def activate_source(self, source_id: int) -> JobSource:
        source = await self.get_by_id(source_id)

        if source.is_active:
            return source

        source = await self.repository.activate(source)

        await self.session.commit()
        await self.session.refresh(source)

        return source

    async def deactivate_source(self, source_id: int) -> JobSource:
        source = await self.get_by_id(source_id)

        if not source.is_active:
            return source

        source = await self.repository.deactivate(source)

        await self.session.commit()
        await self.session.refresh(source)

        return source

    # ---------- DELETE ----------

    async def delete_source(self, source_id: int) -> None:
        source = await self.get_by_id(source_id)

        try:
            await self.repository.delete(source)
            await self.session.commit()

        except IntegrityError:
            await self.session.rollback()

            raise ValueError(
                "Job source tidak bisa dihapus karena masih punya "
                "jobs terkait. Nonaktifkan saja (deactivate) "
                "daripada menghapus."
            )
