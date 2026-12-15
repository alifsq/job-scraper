from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.jobs.repository import JobRepository
from app.modules.companies.repository import CompanyRepository
from app.modules.sources.repository import JobSourceRepository
from app.modules.scraper.schemas import ScrapedJob


class ScraperImportService:

    def __init__(
        self,
        job_repository: JobRepository,
        company_repository: CompanyRepository,
        source_repository: JobSourceRepository,
        session: AsyncSession,
    ):
        self.job_repository = job_repository
        self.company_repository = company_repository
        self.source_repository = source_repository
        self.session = session

    async def import_jobs(
        self,
        jobs: list[ScrapedJob],
    ) -> dict:
        imported = 0
        skipped = 0

        try:
            for scraped_job in jobs:

                # 1. Resolve job source
                source_name = scraped_job.source_name.strip().lower()

                source = await self.source_repository.get_by_name(source_name)

                if not source:
                    raise ValueError(f"Job source '{source_name}' belum terdaftar")

                # 2. Normalize URL
                original_url = str(scraped_job.original_url).strip().rstrip("/")

                # 3. Check duplicate
                existing = await self.job_repository.get_by_source_url(
                    source_id=source.id,
                    original_url=original_url,
                )

                if existing:
                    skipped += 1
                    continue

                # 4. Resolve company
                company_id = None

                company_name = scraped_job.company_name
                company_website = (
                    str(scraped_job.company_website)
                    if scraped_job.company_website
                    else None
                )

                if company_name:
                    company = await self.company_repository.get_by_name(company_name)

                    if not company and company_website:
                        company = await self.company_repository.get_by_website(
                            company_website
                        )

                    if not company:
                        company = await self.company_repository.create(
                            {
                                "name": company_name,
                                "website": company_website,
                                "description": None,
                            }
                        )

                    company_id = company.id

                # 5. Save job
                payload = {
                    "source_id": source.id,
                    "company_id": company_id,
                    "title": scraped_job.title,
                    "description": scraped_job.description,
                    "location": scraped_job.location,
                    "employment_type": scraped_job.employment_type,
                    "experience_level": scraped_job.experience_level,
                    "salary_min": scraped_job.salary_min,
                    "salary_max": scraped_job.salary_max,
                    "salary_currency": scraped_job.salary_currency,
                    "original_url": original_url,
                    "published_at": scraped_job.published_at,
                }

                await self.job_repository.create(payload)
                imported += 1

            # Commit seluruh batch
            await self.session.commit()

            return {
                "total_scraped": len(jobs),
                "total_imported": imported,
                "total_skipped": skipped,
            }

        except Exception:
            await self.session.rollback()
            raise
