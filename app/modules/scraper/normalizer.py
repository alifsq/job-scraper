
import re

from app.modules.scraper.schemas import ScrapedJob


class JobNormalizer:

    @staticmethod
    def normalize_text(value: str | None) -> str | None:
        if not value:
            return None

        value = re.sub(r"\s+", " ", value)
        return value.strip() or None

    @classmethod
    def normalize(cls, job: ScrapedJob) -> ScrapedJob:
        data = job.model_dump()

        data["title"] = cls.normalize_text(data["title"])
        data["company_name"] = cls.normalize_text(data["company_name"])
        data["location"] = cls.normalize_text(data["location"])
        data["description"] = cls.normalize_text(data["description"])
        data["employment_type"] = cls.normalize_text(data["employment_type"])
        data["experience_level"] = cls.normalize_text(data["experience_level"])
        data["original_url"] = str(data["original_url"]).strip()

        if data["company_website"]:
            data["company_website"] = str(data["company_website"])

        return ScrapedJob.model_validate(data)

    @classmethod
    def normalize_many(
        cls,
        jobs: list[ScrapedJob],
    ) -> list[ScrapedJob]:
        normalized_jobs = []

        for job in jobs:
            try:
                normalized_jobs.append(cls.normalize(job))
            except (ValueError, TypeError):
                continue

        return normalized_jobs
