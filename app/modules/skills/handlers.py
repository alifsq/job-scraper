from fastapi import HTTPException, status

from app.modules.skills.service import SkillService


class SkillHandler:
    def __init__(self, service: SkillService):
        self.service = service

    # ---------- SKILL CRUD ----------

    async def create_skill(self, name: str):
        try:
            return await self.service.create_skill(name)

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            )

    async def get_skill(self, skill_id: int):
        try:
            return await self.service.get_skill(skill_id)

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e),
            )

    async def list_skills(self, offset: int = 0, limit: int = 20):
        items, total = await self.service.list_skills(
            offset=offset,
            limit=limit,
        )

        return {
            "items": items,
            "total": total,
            "offset": offset,
            "limit": limit,
        }

    async def update_skill(self, skill_id: int, name: str):
        try:
            return await self.service.update_skill(skill_id, name)

        except ValueError as e:
            error_status = (
                status.HTTP_404_NOT_FOUND
                if str(e) == "Skill tidak ditemukan"
                else status.HTTP_400_BAD_REQUEST
            )

            raise HTTPException(
                status_code=error_status,
                detail=str(e),
            )

    async def delete_skill(self, skill_id: int):
        try:
            await self.service.delete_skill(skill_id)

            return {"message": "Skill berhasil dihapus"}

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e),
            )

    # ---------- USER SKILLS ----------

    async def list_user_skills(self):
        return await self.service.list_user_skills()

    async def add_user_skill(self, skill_id: int):
        try:
            return await self.service.add_user_skill(skill_id)

        except ValueError as e:
            error_status = (
                status.HTTP_404_NOT_FOUND
                if str(e) == "Skill tidak ditemukan"
                else status.HTTP_409_CONFLICT
            )

            raise HTTPException(
                status_code=error_status,
                detail=str(e),
            )

    async def remove_user_skill(self, skill_id: int):
        try:
            await self.service.remove_user_skill(skill_id)

            return {"message": "Skill berhasil dihapus dari profil"}

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e),
            )

    # ---------- JOB SKILLS ----------

    async def list_job_skills(self, job_id: int):
        return await self.service.list_job_skills(job_id)

    async def add_job_skill(self, job_id: int, skill_id: int):
        try:
            return await self.service.add_job_skill(job_id, skill_id)

        except ValueError as e:
            error_status = (
                status.HTTP_404_NOT_FOUND
                if str(e) == "Skill tidak ditemukan"
                else status.HTTP_409_CONFLICT
            )

            raise HTTPException(
                status_code=error_status,
                detail=str(e),
            )

    async def remove_job_skill(self, job_id: int, skill_id: int):
        try:
            await self.service.remove_job_skill(job_id, skill_id)

            return {"message": "Skill berhasil dihapus dari lowongan"}

        except ValueError as e:
            error_status = (
                status.HTTP_404_NOT_FOUND
                if str(e)
                in {
                    "Lowongan tidak ditemukan",
                    "Skill tidak ditemukan",
                    "Skill tidak terhubung dengan lowongan",
                }
                else status.HTTP_400_BAD_REQUEST
            )

            raise HTTPException(
                status_code=error_status,
                detail=str(e),
            )
