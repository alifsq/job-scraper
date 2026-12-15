from fastapi import APIRouter, Depends, Query

from app.modules.matching.dependencies import get_matching_service
from app.modules.matching.handlers import MatchingHandler
from app.modules.matching.service import MatchingService

router = APIRouter(
    prefix="/matching",
    tags=["Matching"],
)


def get_handler(
    service: MatchingService = Depends(get_matching_service),
) -> MatchingHandler:
    return MatchingHandler(service)


# ---------- MATCH SINGLE JOB ----------
@router.get("/{job_id}")
async def match_job(
    job_id: int,
    handler: MatchingHandler = Depends(get_handler),
):
    return await handler.match_job(job_id)


# ---------- MATCH ALL JOBS ----------
@router.get("/")
async def match_all_jobs(
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    handler: MatchingHandler = Depends(get_handler),
):
    return await handler.match_all_jobs(
        offset=offset,
        limit=limit,
    )
