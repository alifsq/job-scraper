from fastapi import APIRouter, Depends, File, Form, Query, status
from fastapi.responses import FileResponse

from pathlib import Path

from app.modules.resumes.dependencies import get_resume_service
from app.modules.resumes.handlers import ResumeHandler
from app.modules.resumes.schemas import ResumeResponse
from app.modules.resumes.service import ResumeService

router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"],
)


def get_resume_handler(
    service: ResumeService = Depends(get_resume_service),
) -> ResumeHandler:
    return ResumeHandler(service)


# ---------- UPLOAD ----------


@router.post(
    "/",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    name: str = Form(...),
    file=File(...),
    handler: ResumeHandler = Depends(get_resume_handler),
):
    return await handler.upload_resume(name, file)


# ---------- READ ----------


@router.get(
    "/",
)
async def list_resumes(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    handler: ResumeHandler = Depends(get_resume_handler),
):
    items, total = await handler.list_resumes(offset, limit)

    return {
        "items": items,
        "total": total,
        "offset": offset,
        "limit": limit,
    }


@router.get(
    "/primary",
    response_model=ResumeResponse | None,
)
async def get_primary_resume(
    handler: ResumeHandler = Depends(get_resume_handler),
):
    return await handler.get_primary_resume()


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
)
async def get_resume(
    resume_id: int,
    handler: ResumeHandler = Depends(get_resume_handler),
):
    return await handler.get_resume(resume_id)


# ---------- UPDATE ----------


@router.patch(
    "/{resume_id}",
    response_model=ResumeResponse,
)
async def update_resume(
    resume_id: int,
    name: str = Form(...),
    handler: ResumeHandler = Depends(get_resume_handler),
):
    return await handler.update_resume(resume_id, name)


@router.patch(
    "/{resume_id}/primary",
    response_model=ResumeResponse,
)
async def set_primary_resume(
    resume_id: int,
    handler: ResumeHandler = Depends(get_resume_handler),
):
    return await handler.set_primary_resume(resume_id)


# ---------- DELETE ----------


@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_resume(
    resume_id: int,
    handler: ResumeHandler = Depends(get_resume_handler),
):
    await handler.delete_resume(resume_id)
    return None


# ---------- DOWNLOAD ----------


@router.get(
    "/{resume_id}/download",
)
async def download_resume(
    resume_id: int,
    handler: ResumeHandler = Depends(get_resume_handler),
):
    resume = await handler.get_resume(resume_id)

    file_path = Path(resume.file_path)

    if not file_path.is_file():
        from fastapi import HTTPException

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File resume tidak ditemukan",
        )

    return FileResponse(
        path=file_path,
        filename=resume.file_name,
        media_type="application/octet-stream",
    )
