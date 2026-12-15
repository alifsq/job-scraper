
from pydantic import BaseModel, Field


class ScraperRunRequest(BaseModel):
    search_term: str = Field(min_length=2, max_length=255)
    location: str = Field(min_length=2, max_length=255)
    site_names: list[str] = Field(min_length=1)
    results_wanted: int = Field(default=20, ge=1, le=100)
    hours_old: int | None = Field(default=72, ge=1)
    country_indeed: str = Field(default="indonesia", min_length=2)


class ScraperRunResponse(BaseModel):
    total_scraped: int
    total_imported: int
    total_skipped: int
