from pydantic import BaseModel, ConfigDict, Field


class SkillMatchItem(BaseModel):
    id: int
    name: str


class JobMatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: int
    job_title: str
    company_name: str | None = None

    match_percentage: float = Field(ge=0, le=100)

    matched_skills: list[SkillMatchItem] = []
    missing_skills: list[SkillMatchItem] = []

    total_required_skills: int
    total_matched_skills: int


class JobMatchListResponse(BaseModel):
    items: list[JobMatchResponse]
    total: int
    offset: int
    limit: int
