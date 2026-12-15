
from fastapi import HTTPException, status

from app.modules.matching.service import MatchingService


class MatchingHandler:
    def __init__(self, service: MatchingService):
        self.service = service

    async def match_job(self, job_id: int):
        try:
            return await self.service.match_job(job_id)

        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e),
            )

    async def match_all_jobs(
        self,
        offset: int = 0,
        limit: int = 20,
    ):
        return await self.service.match_all_jobs(
            offset=offset,
            limit=limit,
        )
