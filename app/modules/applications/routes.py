from fastapi import APIRouter, Depends, Query, Response, status

from app.modules.applications.dependencies import (
    get_application_service,
)
from app.modules.applications.handlers import ApplicationHandler
from app.modules.applications.models import ApplicationStatus
from app.modules.applications.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatusUpdate,
    ApplicationResponse,
)
from app.modules.applications.service import ApplicationService
router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)



def get_application_handler(
    service: ApplicationService = Depends(get_application_service),
) -> ApplicationHandler:
    return ApplicationHandler(service)


# ---------- CREATE ----------


@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_application(
    data: ApplicationCreate,
    handler: ApplicationHandler = Depends(get_application_handler),
):
    return await handler.create(data)


# ---------- READ ----------


@router.get(
    "/",
    response_model=list[ApplicationResponse],
)
async def get_applications(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    application_status: ApplicationStatus | None = Query(default=None),
    handler: ApplicationHandler = Depends(get_application_handler),
):
    return await handler.get_all(
        offset=offset,
        limit=limit,
        application_status=application_status,
    )


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
)
async def get_application(
    application_id: int,
    handler: ApplicationHandler = Depends(get_application_handler),
):
    return await handler.get_by_id(application_id)


# ---------- UPDATE ----------


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
)
async def update_application(
    application_id: int,
    data: ApplicationUpdate,
    handler: ApplicationHandler = Depends(get_application_handler),
):
    return await handler.update(application_id, data)


# ---------- KANBAN STATUS ----------


@router.patch(
    "/{application_id}/status",
    response_model=ApplicationResponse,
)
async def update_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    handler: ApplicationHandler = Depends(get_application_handler),
):
    return await handler.update_status(application_id, data)


# ---------- DELETE ----------


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_application(
    application_id: int,
    handler: ApplicationHandler = Depends(get_application_handler),
):
    await handler.delete(application_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
