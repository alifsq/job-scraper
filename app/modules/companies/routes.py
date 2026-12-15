from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import get_company_service, get_job_service

from app.modules.companies.handlers import (
    create_company_handler,
    delete_company_handler,
    get_companies_handler,
    get_company_handler,
    update_company_handler,
)
from app.modules.companies.schemas import CompanyResponse
from app.modules.companies.schemas import CompanyCreate, CompanyResponse, CompanyUpdate
from app.modules.companies.service import CompanyService

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("/", response_model=CompanyResponse)
async def get_companies(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    service: CompanyService = Depends(get_company_service),
):
    return await get_companies_handler(page, per_page, service)


@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(
    company_id: int,
    service: CompanyService = Depends(get_company_service),
):
    return await get_company_handler(company_id, service)


@router.post(
    "/",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_company(
    data: CompanyCreate,
    service: CompanyService = Depends(get_company_service),
):
    return await create_company_handler(data, service)


@router.patch("/{company_id}", response_model=CompanyResponse)
async def update_company(
    company_id: int,
    data: CompanyUpdate,
    service: CompanyService = Depends(get_company_service),
):
    return await update_company_handler(company_id, data, service)


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: int,
    service: CompanyService = Depends(get_company_service),
):
    return await delete_company_handler(company_id, service)
