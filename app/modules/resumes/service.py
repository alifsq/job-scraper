import logging
import uuid
from pathlib import Path

from fastapi import UploadFile

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.resumes.models import Resume
from app.modules.resumes.repository import ResumeRepository

logger = logging.getLogger(__name__)


class ResumeService:
    ALLOWED_EXTENSIONS = {".pdf", ".docx"}

    def __init__(
        self,
        repository: ResumeRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.session = session

        self.storage_dir = Path("storage/resumes")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    # ---------- VALIDATION ----------

    def _validate_file(self, file: UploadFile) -> str:
        if not file.filename:
            raise ValueError("File name tidak ditemukan")

        extension = Path(file.filename).suffix.lower()

        if extension not in self.ALLOWED_EXTENSIONS:
            raise ValueError("Format file harus PDF atau DOCX")

        return extension

    async def _read_file(self, file: UploadFile) -> bytes:
        content = await file.read()

        if not content:
            raise ValueError("File tidak boleh kosong")

        if len(content) > settings.max_upload_size:
            raise ValueError("Ukuran file melebihi batas upload")

        return content

    # ---------- CREATE / UPLOAD ----------

    async def upload_resume(
        self,
        name: str,
        file: UploadFile,
    ) -> Resume:
        extension = self._validate_file(file)
        content = await self._read_file(file)

        generated_name = f"{uuid.uuid4().hex}{extension}"
        file_path = self.storage_dir / generated_name

        payload = {
            "name": name,
            "file_name": file.filename,
            "file_path": str(file_path),
            "file_type": extension.lstrip("."),
            "is_primary": False,
        }

        try:
            file_path.write_bytes(content)

            resume = await self.repository.create(payload)

            await self.session.commit()
            await self.session.refresh(resume)

            return resume

        except Exception:
            await self.session.rollback()

            if file_path.exists():
                file_path.unlink()

            raise

        finally:
            await file.close()

    # ---------- READ ----------

    async def get_by_id(self, resume_id: int) -> Resume:
        resume = await self.repository.get_by_id(resume_id)

        if not resume:
            raise ValueError(f"Resume dengan id {resume_id} tidak ditemukan")

        return resume

    async def list_resumes(
        self,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Resume], int]:
        items = await self.repository.get_all(
            offset=offset,
            limit=limit,
        )

        total = await self.repository.count()

        return items, total

    async def get_primary_resume(self) -> Resume | None:
        return await self.repository.get_primary()

    # ---------- UPDATE ----------

    async def update_resume(
        self,
        resume_id: int,
        name: str,
    ) -> Resume:
        resume = await self.get_by_id(resume_id)

        try:
            resume = await self.repository.update(
                resume,
                {"name": name},
            )

            await self.session.commit()
            await self.session.refresh(resume)

            return resume

        except Exception:
            await self.session.rollback()
            raise

    # ---------- SET PRIMARY ----------

    async def set_primary_resume(self, resume_id: int) -> Resume:
        resume = await self.get_by_id(resume_id)

        try:
            await self.repository.clear_primary()
            resume = await self.repository.set_primary(resume)

            await self.session.commit()
            await self.session.refresh(resume)

            return resume

        except Exception:
            await self.session.rollback()
            raise

    # ---------- DELETE ----------

    async def delete_resume(self, resume_id: int) -> None:
        resume = await self.get_by_id(resume_id)

        file_path = Path(resume.file_path)

        try:
            await self.repository.delete(resume)
            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

        if file_path.exists():
            file_path.unlink()
