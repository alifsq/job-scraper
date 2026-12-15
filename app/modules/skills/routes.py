
from fastapi import APIRouter, Depends, Query, status

from app.modules.skills.dependencies import get_skill_service
from app.modules.skills.handlers import SkillHandler
from app.modules.skills.schemas import (
    SkillCreate,
    SkillUpdate,
    SkillResponse,
    UserSkillCreate,
    UserSkillResponse,
    JobSkillCreate,
    JobSkillResponse,
)
from app.modules.skills.service import SkillService

router = APIRouter(
    prefix="/skills",
    tags=["Skills"],
)


def get_handler(
    service: SkillService = Depends(get_skill_service),
) -> SkillHandler:
    return SkillHandler(service)


# ---------- USER SKILLS ----------

@router.get(
    "/me",
    response_model=list[UserSkillResponse],
)
async def list_user_skills(
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.list_user_skills()


@router.post(
    "/me",
    response_model=UserSkillResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_user_skill(
    payload: UserSkillCreate,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.add_user_skill(payload.skill_id)


@router.delete(
    "/me/{skill_id}",
    status_code=status.HTTP_200_OK,
)
async def remove_user_skill(
    skill_id: int,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.remove_user_skill(skill_id)


# ---------- JOB SKILLS ----------

@router.get(
    "/jobs/{job_id}",
    response_model=list[JobSkillResponse],
)
async def list_job_skills(
    job_id: int,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.list_job_skills(job_id)


@router.post(
    "/jobs/{job_id}",
    response_model=JobSkillResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_job_skill(
    job_id: int,
    payload: JobSkillCreate,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.add_job_skill(job_id, payload.skill_id)


@router.delete(
    "/jobs/{job_id}/{skill_id}",
    status_code=status.HTTP_200_OK,
)
async def remove_job_skill(
    job_id: int,
    skill_id: int,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.remove_job_skill(job_id, skill_id)


# ---------- SKILL CRUD ----------

@router.post(
    "/",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_skill(
    payload: SkillCreate,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.create_skill(payload.name)


@router.get(
    "/",
    response_model=dict,
)
async def list_skills(
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.list_skills(offset, limit)


@router.get(
    "/{skill_id}",
    response_model=SkillResponse,
)
async def get_skill(
    skill_id: int,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.get_skill(skill_id)


@router.patch(
    "/{skill_id}",
    response_model=SkillResponse,
)
async def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.update_skill(skill_id, payload.name)


@router.delete(
    "/{skill_id}",
    status_code=status.HTTP_200_OK,
)
async def delete_skill(
    skill_id: int,
    handler: SkillHandler = Depends(get_handler),
):
    return await handler.delete_skill(skill_id)
