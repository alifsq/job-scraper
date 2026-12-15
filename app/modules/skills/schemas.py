from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# ---------- SKILL ----------


class SkillBase(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )


class SkillResponse(SkillBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    normalized_name: str
    created_at: datetime


# ---------- USER SKILL ----------


class UserSkillCreate(BaseModel):
    skill_id: int = Field(gt=0)


class UserSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    skill_id: int
    created_at: datetime
    skill: SkillResponse


# ---------- JOB SKILL ----------


class JobSkillCreate(BaseModel):
    skill_id: int = Field(gt=0)


class JobSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    skill_id: int
    created_at: datetime
    skill: SkillResponse
