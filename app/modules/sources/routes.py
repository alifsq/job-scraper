from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import get_job_source_service
from app.modules.sources import handlers
from app.modules.sources.schemas import (
    JobSourceCreate,
    JobSourceUpdate,
    JobSourceResponse,
    JobSourceListResponse,
)
from app.modules.sources.service import JobSourceService

router = APIRouter(prefix="/sources", tags=["Job Sources"])


# ---------- READ ----------
@router.get("/", response_model=JobSourceListResponse)
async def list_sources(
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    active_only: bool = False,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.get_sources_handler(
        offset=offset,
        limit=limit,
        active_only=active_only,
        service=service,
    )


@router.get("/active", response_model=list[JobSourceResponse])
async def list_active_sources(
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.get_active_sources_handler(service)


@router.get("/{source_id}", response_model=JobSourceResponse)
async def get_source(
    source_id: int,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.get_source_handler(source_id, service)


# ---------- CREATE ----------
@router.post(
    "/",
    response_model=JobSourceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_source(
    data: JobSourceCreate,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.create_source_handler(data, service)


# ---------- UPDATE ----------
@router.patch("/{source_id}", response_model=JobSourceResponse)
async def update_source(
    source_id: int,
    data: JobSourceUpdate,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.update_source_handler(source_id, data, service)


# ---------- ACTIVATE / DEACTIVATE ----------
@router.patch("/{source_id}/activate", response_model=JobSourceResponse)
async def activate_source(
    source_id: int,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.activate_source_handler(source_id, service)


@router.patch("/{source_id}/deactivate", response_model=JobSourceResponse)
async def deactivate_source(
    source_id: int,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.deactivate_source_handler(source_id, service)


# ---------- DELETE ----------
@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(
    source_id: int,
    service: JobSourceService = Depends(get_job_source_service),
):
    return await handlers.delete_source_handler(source_id, service)
