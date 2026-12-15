from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import get_job_service
from app.modules.jobs.handlers import (
    create_job_handler,
    delete_job_handler,
    get_job_handler,
    get_jobs_handler,
    update_job_handler,
)
from app.modules.jobs.schemas import JobCreate, JobResponse, JobUpdate
from app.modules.jobs.service import JobService

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_job(
    data: JobCreate,
    service: JobService = Depends(get_job_service),
):
    return await create_job_handler(data, service)


@router.get("/")
async def get_jobs(
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    service: JobService = Depends(get_job_service),
):
    return await get_jobs_handler(page, per_page, service)


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
async def get_job(
    job_id: int,
    service: JobService = Depends(get_job_service),
):
    return await get_job_handler(job_id, service)


@router.patch(
    "/{job_id}",
    response_model=JobResponse,
)
async def update_job(
    job_id: int,
    data: JobUpdate,
    service: JobService = Depends(get_job_service),
):
    return await update_job_handler(job_id, data, service)


@router.delete(
    "/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_job(
    job_id: int,
    service: JobService = Depends(get_job_service),
):
    await delete_job_handler(job_id, service)
