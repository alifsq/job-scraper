
from app.modules.scraper.runner import ScraperRunner
from app.modules.scraper.adapters.jobspy import JobSpyAdapter
from app.modules.scraper.import_service import ScraperImportService


class ScraperHandler:
    def __init__(self, import_service: ScraperImportService):
        self.import_service = import_service
        self.runner = ScraperRunner()

    async def scrape_and_import(
        self,
        search_term: str,
        location: str,
        site_names: list[str],
        results_wanted: int = 20,
        hours_old: int | None = 72,
        country_indeed: str = "indonesia",
    ) -> dict:
        adapter = JobSpyAdapter()

        # Scraping + normalisasi + deduplikasi
        jobs = await self.runner.run(
            adapter=adapter,
            search_term=search_term,
            location=location,
            site_names=site_names,
            results_wanted=results_wanted,
            hours_old=hours_old,
            country_indeed=country_indeed,
        )

        # Import ke database
        result = await self.import_service.import_jobs(jobs)

        return result
