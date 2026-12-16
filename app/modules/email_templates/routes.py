from fastapi import APIRouter, Depends, Query, status

from app.modules.email_templates.dependencies import (
    get_email_template_service,
)
from app.modules.email_templates.models import EmailTemplate
from app.modules.email_templates.schemas import (
    EmailTemplateCreate,
    EmailTemplateResponse,
    EmailTemplateUpdate,
)
from app.modules.email_templates.service import EmailTemplateService

router = APIRouter(
    prefix="/email_templates", tags=["Email_Templates"]
)


@router.post(
    "/",
    response_model=EmailTemplateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_email_template(
    data: EmailTemplateCreate,
    service: EmailTemplateService = Depends(get_email_template_service),
):
    return await service.create(data)


@router.get(
    "/",
    response_model=list[EmailTemplateResponse],
)
async def get_email_templates(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    active_only: bool = Query(default=False),
    service: EmailTemplateService = Depends(get_email_template_service),
):
    return await service.get_all(
        offset=offset,
        limit=limit,
        active_only=active_only,
    )


@router.get(
    "/position/{position}",
    response_model=list[EmailTemplateResponse],
)
async def get_email_templates_by_position(
    position: str,
    service: EmailTemplateService = Depends(get_email_template_service),
):
    return await service.get_by_position(position)


@router.get(
    "/{template_id}",
    response_model=EmailTemplateResponse,
)
async def get_email_template(
    template_id: int,
    service: EmailTemplateService = Depends(get_email_template_service),
):
    return await service.get_by_id(template_id)


@router.patch(
    "/{template_id}",
    response_model=EmailTemplateResponse,
)
async def update_email_template(
    template_id: int,
    data: EmailTemplateUpdate,
    service: EmailTemplateService = Depends(get_email_template_service),
):
    return await service.update(template_id, data)


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_email_template(
    template_id: int,
    service: EmailTemplateService = Depends(get_email_template_service),
):
    await service.delete(template_id)
