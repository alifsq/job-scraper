
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SourceType(str, Enum):
    JOB_PLATFORM = "JOB_PLATFORM"
    COMPANY_CAREER = "COMPANY_CAREER"


class JobSourceBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    source_type: SourceType
    base_url: HttpUrl
    is_active: bool = True


class JobSourceCreate(JobSourceBase):
    pass


class JobSourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    source_type: SourceType | None = None
    base_url: HttpUrl | None = None
    is_active: bool | None = None


class JobSourceResponse(JobSourceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime

class JobSourceListResponse(BaseModel):
    items: list[JobSourceResponse]
    total: int
    offset: int
    limit: int