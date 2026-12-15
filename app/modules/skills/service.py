from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.jobs.repository import JobRepository
from app.modules.skills.models import Skill
from app.modules.skills.repository import SkillRepository


class SkillService:
    def __init__(
        self,
        repository: SkillRepository,
        job_repository: JobRepository,
        session: AsyncSession,
    ):
        self.repository = repository
        self.job_repository = job_repository
        self.session = session

    # ---------- HELPERS ----------

    @staticmethod
    def normalize_name(name: str) -> str:
        return " ".join(name.strip().lower().split())

    async def _commit(self):
        try:
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Data skill sudah tersedia")

    # ---------- SKILL CRUD ----------

    async def create_skill(self, name: str) -> Skill:
        normalized_name = self.normalize_name(name)

        if not normalized_name:
            raise ValueError("Nama skill tidak boleh kosong")

        existing = await self.repository.get_by_name(normalized_name)

        if existing:
            raise ValueError("Skill sudah tersedia")

        try:
            skill = await self.repository.create(
                {
                    "name": name.strip(),
                    "normalized_name": normalized_name,
                }
            )

            await self._commit()
            await self.session.refresh(skill)

            return skill

        except Exception:
            await self.session.rollback()
            raise

    async def get_skill(self, skill_id: int) -> Skill:
        skill = await self.repository.get_by_id(skill_id)

        if not skill:
            raise ValueError("Skill tidak ditemukan")

        return skill

    async def list_skills(
        self,
        offset: int = 0,
        limit: int = 20,
    ):
        items = await self.repository.get_all(
            offset=offset,
            limit=limit,
        )
        total = await self.repository.count()

        return items, total

    async def update_skill(
        self,
        skill_id: int,
        name: str,
    ) -> Skill:
        skill = await self.get_skill(skill_id)
        normalized_name = self.normalize_name(name)

        if not normalized_name:
            raise ValueError("Nama skill tidak boleh kosong")

        existing = await self.repository.get_by_name(normalized_name)

        if existing and existing.id != skill_id:
            raise ValueError("Nama skill sudah digunakan")

        try:
            skill = await self.repository.update(
                skill,
                {
                    "name": name.strip(),
                    "normalized_name": normalized_name,
                },
            )

            await self.session.commit()
            await self.session.refresh(skill)

            return skill

        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Nama skill sudah digunakan")

        except Exception:
            await self.session.rollback()
            raise

    async def delete_skill(self, skill_id: int) -> None:
        skill = await self.get_skill(skill_id)

        try:
            await self.repository.delete(skill)
            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

    # ---------- USER SKILLS ----------

    async def list_user_skills(self):
        return await self.repository.get_user_skills()

    async def add_user_skill(self, skill_id: int):
        await self.get_skill(skill_id)

        try:
            user_skill = await self.repository.add_user_skill(skill_id)
            await self.session.commit()
            await self.session.refresh(user_skill)

            return user_skill

        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Skill sudah ada di profil pengguna")

        except Exception:
            await self.session.rollback()
            raise

    async def remove_user_skill(self, skill_id: int) -> None:
        await self.get_skill(skill_id)

        try:
            user_skill = await self.repository.get_user_skill(skill_id)

            if not user_skill:
                raise ValueError("Skill tidak ada di profil pengguna")

            await self.repository.remove_user_skill(skill_id)
            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

    # ---------- JOB SKILLS ----------

    async def list_job_skills(self, job_id: int):
        return await self.repository.get_job_skills(job_id)

    async def add_job_skill(self, job_id: int, skill_id: int):
        # Validasi lowongan
        job = await self.job_repository.get_by_id(job_id)

        if not job:
            raise ValueError("Lowongan tidak ditemukan")

        # Validasi skill
        await self.get_skill(skill_id)

        try:
            job_skill = await self.repository.add_job_skill(
                job_id=job_id,
                skill_id=skill_id,
            )
            await self.session.commit()
            await self.session.refresh(job_skill)
            return job_skill

        except IntegrityError:
            await self.session.rollback()
            raise ValueError("Skill sudah terhubung dengan lowongan")

        except Exception:
            await self.session.rollback()
            raise


async def remove_job_skill(
    self,
    job_id: int,
    skill_id: int,
) -> None:
    # Validasi lowongan
    job = await self.job_repository.get_by_id(job_id)

    if not job:
        raise ValueError("Lowongan tidak ditemukan")

    # Validasi skill
    await self.get_skill(skill_id)

    try:
        job_skill = await self.repository.get_job_skill(
            job_id=job_id,
            skill_id=skill_id,
        )

        if not job_skill:
            raise ValueError("Skill tidak terhubung dengan lowongan")

        await self.repository.remove_job_skill(
            job_id=job_id,
            skill_id=skill_id,
        )

        await self.session.commit()

    except Exception:
        await self.session.rollback()
        raise
