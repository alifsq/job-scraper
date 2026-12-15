import logging

from app.modules.scraper.base import BaseScraper
from app.modules.scraper.schemas import ScrapedJob
from app.modules.scraper.normalizer import JobNormalizer

logger = logging.getLogger(__name__)


class ScraperRunner:

    def __init__(self):
        self.normalizer = JobNormalizer()

    async def run(
        self,
        adapter: BaseScraper,
        **kwargs,
    ) -> list[ScrapedJob]:
        logger.info("Starting scraper: %s", adapter.__class__.__name__)

        # 1. Ambil data dari adapter
        scraped_jobs = await adapter.scrape(**kwargs)

        logger.info("Scraped %d jobs", len(scraped_jobs))

        # 2. Normalisasi data
        normalized_jobs = self.normalizer.normalize_many(scraped_jobs)

        logger.info("Normalized %d jobs", len(normalized_jobs))

        # 3. Deduplikasi berdasarkan original_url
        unique_jobs = self._deduplicate(normalized_jobs)

        logger.info(
            "Deduplication completed: %d unique jobs",
            len(unique_jobs),
        )

        return unique_jobs

    @staticmethod
    def _deduplicate(
        jobs: list[ScrapedJob],
    ) -> list[ScrapedJob]:
        unique_jobs = []
        seen_urls = set()

        for job in jobs:
            url = str(job.original_url).strip().rstrip("/")

            if url in seen_urls:
                continue

            seen_urls.add(url)
            unique_jobs.append(job)

        return unique_jobs
