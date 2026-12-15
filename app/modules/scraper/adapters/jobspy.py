
import asyncio
import logging
from datetime import datetime
from decimal import Decimal
from typing import Any

import pandas as pd
from jobspy import scrape_jobs
from pydantic import ValidationError

from app.modules.scraper.base import BaseScraper
from app.modules.scraper.schemas import ScrapedJob


logger = logging.getLogger(__name__)


class JobSpyAdapter(BaseScraper):
    """Scrape job boards using python-jobspy."""

    async def scrape(
        self,
        search_term: str,
        location: str,
        site_names: list[str],
        results_wanted: int = 20,
        hours_old: int | None = None,
        country_indeed: str = "indonesia",
    ) -> list[ScrapedJob]:

        if not search_term.strip():
            raise ValueError("search_term cannot be empty")

        if not location.strip():
            raise ValueError("location cannot be empty")

        if not site_names:
            raise ValueError("site_names cannot be empty")

        if results_wanted < 1:
            raise ValueError("results_wanted must be positive")

        logger.info(
            "Starting JobSpy",
            extra={
                "search_term": search_term,
                "location": location,
                "site_names": site_names,
            },
        )

        dataframe = await asyncio.to_thread(
            scrape_jobs,
            site_name=site_names,
            search_term=search_term,
            location=location,
            results_wanted=results_wanted,
            hours_old=hours_old,
            country_indeed=country_indeed,
        )

        if dataframe.empty:
            logger.info("JobSpy returned zero jobs")
            return []

        jobs: list[ScrapedJob] = []

        for row in dataframe.to_dict(orient="records"):
            job = self._to_scraped_job(row)

            if job is not None:
                jobs.append(job)

        logger.info(
            "JobSpy completed",
            extra={
                "total_found": len(dataframe),
                "total_valid": len(jobs),
            },
        )

        return jobs

    @staticmethod
    def _clean_value(value: Any) -> Any:
        if value is None:
            return None

        try:
            if pd.isna(value):
                return None
        except (TypeError, ValueError):
            pass

        if isinstance(value, pd.Timestamp):
            return value.to_pydatetime()

        return value

    @classmethod
    def _to_scraped_job(
        cls,
        row: dict[str, Any],
    ) -> ScrapedJob | None:

        title = cls._clean_value(row.get("title"))
        job_url = cls._clean_value(row.get("job_url"))

        if not title or not job_url:
            return None

        salary_min = cls._clean_value(row.get("min_amount"))
        salary_max = cls._clean_value(row.get("max_amount"))

        data = {
            "title": str(title).strip(),
            "source_name": cls._clean_value(row.get("site")),
            "company_name": cls._clean_value(row.get("company")),
            "company_website": cls._clean_value(row.get("company_url")),
            "location": cls._clean_value(row.get("location")),
            "description": cls._clean_value(row.get("description")),
            "employment_type": cls._clean_value(row.get("job_type")),
            "experience_level": None,
            "salary_min": (
                Decimal(str(salary_min))
                if salary_min is not None else None
            ),
            "salary_max": (
                Decimal(str(salary_max))
                if salary_max is not None else None
            ),
            "salary_currency": cls._clean_value(row.get("currency")),
            "original_url": str(job_url),
            "published_at": cls._clean_value(row.get("date_posted")),
        }

        try:
            return ScrapedJob.model_validate(data)

        except (ValidationError, ValueError, TypeError):
            logger.warning(
                "Skipping invalid job",
                extra={"job_url": str(job_url)},
                exc_info=True,
            )
            return None
