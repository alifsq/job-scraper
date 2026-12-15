from app.modules.matching.repository import MatchingRepository


class MatchingService:
    def __init__(self, repository: MatchingRepository):
        self.repository = repository

    @staticmethod
    def calculate_match(user_skills, job_skills) -> dict:
        user_skill_map = {skill.normalized_name: skill for skill in user_skills}

        job_skill_map = {skill.normalized_name: skill for skill in job_skills}

        required_skills = set(job_skill_map.keys())
        owned_skills = set(user_skill_map.keys())

        matched_names = required_skills & owned_skills
        missing_names = required_skills - owned_skills

        total_required = len(required_skills)
        total_matched = len(matched_names)

        percentage = (
            (total_matched / total_required) * 100 if total_required > 0 else 0.0
        )

        return {
            "match_percentage": round(percentage, 2),
            "matched_skills": [
                {
                    "id": job_skill_map[name].id,
                    "name": job_skill_map[name].name,
                }
                for name in sorted(matched_names)
            ],
            "missing_skills": [
                {
                    "id": job_skill_map[name].id,
                    "name": job_skill_map[name].name,
                }
                for name in sorted(missing_names)
            ],
            "total_required_skills": total_required,
            "total_matched_skills": total_matched,
        }

    async def match_job(self, job_id: int):
        job = await self.repository.get_job_by_id(job_id)

        if not job:
            raise ValueError("Lowongan tidak ditemukan")

        user_skills = await self.repository.get_user_skills()
        job_skills = await self.repository.get_job_skills(job_id)

        match_result = self.calculate_match(
            user_skills=user_skills,
            job_skills=job_skills,
        )

        return {
            "job_id": job.id,
            "job_title": job.title,
            "company_name": job.company.name if job.company else None,
            **match_result,
        }

    async def match_all_jobs(
        self,
        offset: int = 0,
        limit: int = 20,
    ):
        jobs = await self.repository.get_all_jobs(
            offset=offset,
            limit=limit,
        )

        user_skills = await self.repository.get_user_skills()

        results = []

        for job in jobs:
            job_skills = await self.repository.get_job_skills(job.id)

            match_result = self.calculate_match(
                user_skills=user_skills,
                job_skills=job_skills,
            )

            results.append(
                {
                    "job_id": job.id,
                    "job_title": job.title,
                    "company_name": job.company.name if job.company else None,
                    **match_result,
                }
            )

        results.sort(
            key=lambda item: item["match_percentage"],
            reverse=True,
        )

        total = await self.repository.count_jobs()

        return {
            "items": results,
            "total": total,
            "offset": offset,
            "limit": limit,
        }
