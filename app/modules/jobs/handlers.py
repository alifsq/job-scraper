from fastapi import HTTPException, status

from app.modules.jobs.schemas import JobCreate, JobUpdate
from app.modules.jobs.service import (
    JobAlreadyExistsError,
    JobNotFoundError,
    JobService,
)


async def create_job_handler(
    data: JobCreate,
    service: JobService,
):
    try:
        return await service.create(data)
    except JobAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


async def get_jobs_handler(
    page: int,
    per_page: int,
    service: JobService,
):
    return await service.get_all(page, per_page)


async def get_job_handler(
    job_id: int,
    service: JobService,
):
    try:
        return await service.get_by_id(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


async def update_job_handler(
    job_id: int,
    data: JobUpdate,
    service: JobService,
):
    try:
        return await service.update(job_id, data)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


async def delete_job_handler(
    job_id: int,
    service: JobService,
):
    try:
        await service.delete(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
