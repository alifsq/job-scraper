from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResumeBase(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )


class ResumeCreate(ResumeBase):
    file_name: str = Field(
        min_length=1,
        max_length=255,
    )

    file_path: str = Field(
        min_length=1,
        max_length=500,
    )

    file_type: str = Field(
        min_length=1,
        max_length=20,
    )


class ResumeUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )


class ResumeResponse(ResumeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    file_path: str
    file_type: str
    is_primary: bool
    created_at: datetime
    updated_at: datetime
