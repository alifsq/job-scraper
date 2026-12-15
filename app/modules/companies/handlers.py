from fastapi import HTTPException, status

from app.modules.companies.schemas import CompanyCreate, CompanyUpdate
from app.modules.companies.service import (
    CompanyAlreadyExistsError,
    CompanyNotFoundError,
    CompanyService,
)


async def create_company_handler(
    data: CompanyCreate,
    service: CompanyService,
):
    try:
        return await service.create(data)
    except CompanyAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


async def get_companies_handler(
    page: int,
    per_page: int,
    service: CompanyService,
):
    return await service.get_all(
        page=page,
        per_page=per_page,
    )


async def get_company_handler(
    company_id: int,
    service: CompanyService,
):
    try:
        return await service.get_by_id(company_id)
    except CompanyNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


async def update_company_handler(
    company_id: int,
    data: CompanyUpdate,
    service: CompanyService,
):
    try:
        return await service.update(company_id, data)
    except CompanyNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except CompanyAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


async def delete_company_handler(
    company_id: int,
    service: CompanyService,
):
    try:
        await service.delete(company_id)
    except CompanyNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
