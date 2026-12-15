from fastapi import HTTPException, status, UploadFile

from app.modules.resumes.models import Resume
from app.modules.resumes.service import ResumeService


class ResumeHandler:
    def __init__(self, service: ResumeService):
        self.service = service

    # ---------- UPLOAD ----------

    async def upload_resume(
        self,
        name: str,
        file: UploadFile,
    ) -> Resume:
        try:
            return await self.service.upload_resume(name, file)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )

    # ---------- READ ----------

    async def get_resume(self, resume_id: int) -> Resume:
        try:
            return await self.service.get_by_id(resume_id)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    async def list_resumes(
        self,
        offset: int = 0,
        limit: int = 20,
    ):
        return await self.service.list_resumes(
            offset=offset,
            limit=limit,
        )

    async def get_primary_resume(self) -> Resume | None:
        return await self.service.get_primary_resume()

    # ---------- UPDATE ----------

    async def update_resume(
        self,
        resume_id: int,
        name: str,
    ) -> Resume:
        try:
            return await self.service.update_resume(
                resume_id,
                name,
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    # ---------- SET PRIMARY ----------

    async def set_primary_resume(self, resume_id: int) -> Resume:
        try:
            return await self.service.set_primary_resume(resume_id)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )

    # ---------- DELETE ----------

    async def delete_resume(self, resume_id: int) -> None:
        try:
            await self.service.delete_resume(resume_id)

        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            )
