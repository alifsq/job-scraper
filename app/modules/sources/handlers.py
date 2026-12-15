from fastapi import HTTPException, status

from app.modules.sources.exceptions import (
    JobSourceAlreadyExistsError,
    JobSourceHasJobsError,
    JobSourceNotFoundError,
)
from app.modules.sources.schemas import JobSourceCreate, JobSourceUpdate
from app.modules.sources.service import JobSourceService


# ---------- READ ----------

async def get_sources_handler(
    offset: int,
    limit: int,
    active_only: bool,
    service: JobSourceService,
):
    items, total = await service.list_sources(
        offset=offset,
        limit=limit,
        active_only=active_only,
    )
    return {
        "items": items,
        "total": total,
        "offset": offset,
        "limit": limit,
    }


async def get_active_sources_handler(
    service: JobSourceService,
):
    return await service.get_active_sources()


async def get_source_handler(
    source_id: int,
    service: JobSourceService,
):
    try:
        return await service.get_by_id(source_id)
    except JobSourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ---------- CREATE ----------

async def create_source_handler(
    data: JobSourceCreate,
    service: JobSourceService,
):
    try:
        return await service.create_source(data)
    except JobSourceAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


# ---------- UPDATE ----------

async def update_source_handler(
    source_id: int,
    data: JobSourceUpdate,
    service: JobSourceService,
):
    try:
        return await service.update_source(source_id, data)
    except JobSourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except JobSourceAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


# ---------- ACTIVATE / DEACTIVATE ----------

async def activate_source_handler(
    source_id: int,
    service: JobSourceService,
):
    try:
        return await service.activate_source(source_id)
    except JobSourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


async def deactivate_source_handler(
    source_id: int,
    service: JobSourceService,
):
    try:
        return await service.deactivate_source(source_id)
    except JobSourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


# ---------- DELETE ----------

async def delete_source_handler(
    source_id: int,
    service: JobSourceService,
):
    try:
        await service.delete_source(source_id)
    except JobSourceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except JobSourceHasJobsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )