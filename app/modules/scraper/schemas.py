from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class ScrapedJob(BaseModel):
    """Canonical job data emitted by scraper adapters."""

    model_config = ConfigDict(
        extra="ignore",
        str_strip_whitespace=True,
    )

    title: str = Field(min_length=1, max_length=255)
    company_name: str | None = Field(default=None, max_length=255)
    company_website: HttpUrl | None = None
    location: str | None = Field(default=None, max_length=255)
    description: str | None = None
    employment_type: str | None = Field(default=None, max_length=50)
    experience_level: str | None = Field(default=None, max_length=50)
    salary_min: Decimal | None = Field(default=None, ge=0)
    salary_max: Decimal | None = Field(default=None, ge=0)
    salary_currency: str | None = Field(default=None, min_length=3, max_length=3)
    original_url: HttpUrl
    published_at: datetime | None = None
    source_name: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_min > self.salary_max
        ):
            raise ValueError("salary_min cannot exceed salary_max")

        return self


class ScrapeResult(BaseModel):
    source_id: int
    source_name: str
    total_found: int = 0
    total_saved: int = 0
    total_updated: int = 0
    total_skipped: int = 0
    errors: list[str] = Field(default_factory=list)
