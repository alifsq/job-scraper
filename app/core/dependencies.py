from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.companies.repository import CompanyRepository
from app.modules.companies.service import CompanyService
from app.modules.jobs.repository import JobRepository
from app.modules.jobs.service import JobService
from app.modules.scraper.import_service import ScraperImportService
from app.modules.sources.repository import JobSourceRepository
from app.modules.sources.service import JobSourceService

# ---------- Repositories ----------


def get_company_repository(
    session: AsyncSession = Depends(get_db),
) -> CompanyRepository:
    return CompanyRepository(session)


def get_job_repository(
    session: AsyncSession = Depends(get_db),
) -> JobRepository:
    return JobRepository(session)


def get_job_source_repository(
    session: AsyncSession = Depends(get_db),
) -> JobSourceRepository:
    return JobSourceRepository(session)


# ---------- Services ----------


def get_company_service(
    session: AsyncSession = Depends(get_db),
    repository: CompanyRepository = Depends(get_company_repository),
) -> CompanyService:
    return CompanyService(repository=repository, session=session)


def get_job_source_service(
    session: AsyncSession = Depends(get_db),
    repository: JobSourceRepository = Depends(get_job_source_repository),
) -> JobSourceService:
    return JobSourceService(repository=repository, session=session)


def get_job_service(
    session: AsyncSession = Depends(get_db),
    repository: JobRepository = Depends(get_job_repository),
    company_repository: CompanyRepository = Depends(get_company_repository),
) -> JobService:
    return JobService(
        repository=repository,
        company_repository=company_repository,
        session=session,
    )


# Scrapper Engine
def get_scraper_import_service(
    session: AsyncSession = Depends(get_db),
) -> ScraperImportService:
    job_repository = JobRepository(session)
    company_repository = CompanyRepository(session)
    source_repository = JobSourceRepository(session)

    return ScraperImportService(
        job_repository=job_repository,
        company_repository=company_repository,
        source_repository=source_repository,
        session=session,
    )
