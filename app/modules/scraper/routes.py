
from fastapi import APIRouter, Depends

from app.modules.scraper.api_schemas import (
    ScraperRunRequest,
    ScraperRunResponse,
)
from app.core.dependencies import get_scraper_import_service
from app.modules.scraper.handlers import ScraperHandler
from app.modules.scraper.import_service import ScraperImportService


router = APIRouter(
    prefix="/scraper",
    tags=["Scraper"],
)


def get_scraper_handler(
    service: ScraperImportService = Depends(
        get_scraper_import_service
    ),
) -> ScraperHandler:
    return ScraperHandler(import_service=service)


@router.post("/run", response_model=ScraperRunResponse)
async def run_scraper(
    payload: ScraperRunRequest,
    handler: ScraperHandler = Depends(get_scraper_handler),
):
    return await handler.scrape_and_import(
        search_term=payload.search_term,
        location=payload.location,
        site_names=payload.site_names,
        results_wanted=payload.results_wanted,
        hours_old=payload.hours_old,
        country_indeed=payload.country_indeed,
    )
