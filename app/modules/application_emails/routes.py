from datetime import datetime

from fastapi import APIRouter, Depends, Query, status

from app.modules.application_emails.dependencies import (
    get_application_email_service,
)
from app.modules.application_emails.handlers import ApplicationEmailHandler
from app.modules.application_emails.models import EmailStatus
from app.modules.application_emails.schemas import (
    ApplicationEmailCreate,
    ApplicationEmailResponse,
    ApplicationEmailUpdate,
)
from app.modules.application_emails.service import ApplicationEmailService

router = APIRouter(
    prefix="/application_emails",
    tags=["Application_Emails"],
)


def get_application_email_handler(
    service: ApplicationEmailService = Depends(get_application_email_service),
) -> ApplicationEmailHandler:
    return ApplicationEmailHandler(service)


@router.post(
    "/",
    response_model=ApplicationEmailResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_application_email(
    data: ApplicationEmailCreate,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.create(data)


@router.get(
    "/",
    response_model=list[ApplicationEmailResponse],
)
async def get_application_emails(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    application_id: int | None = Query(default=None, gt=0),
    email_status: EmailStatus | None = None,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.get_all(
        offset=offset,
        limit=limit,
        application_id=application_id,
        email_status=email_status,
    )


@router.get(
    "/application/{application_id}",
    response_model=list[ApplicationEmailResponse],
)
async def get_emails_by_application(
    application_id: int,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.get_by_application(application_id)


@router.get(
    "/{email_id}",
    response_model=ApplicationEmailResponse,
)
async def get_application_email(
    email_id: int,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.get_by_id(email_id)


@router.patch(
    "/{email_id}",
    response_model=ApplicationEmailResponse,
)
async def update_application_email(
    email_id: int,
    data: ApplicationEmailUpdate,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.update(email_id, data)


@router.patch(
    "/{email_id}/schedule",
    response_model=ApplicationEmailResponse,
)
async def schedule_application_email(
    email_id: int,
    scheduled_at: datetime,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.schedule(email_id, scheduled_at)


@router.delete(
    "/{email_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_application_email(
    email_id: int,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    await handler.delete(email_id)


@router.post(
    "/{email_id}/send",
    response_model=ApplicationEmailResponse,
    status_code=status.HTTP_200_OK,
)
async def send_application_email(
    email_id: int,
    handler: ApplicationEmailHandler = Depends(get_application_email_handler),
):
    return await handler.send(email_id)
