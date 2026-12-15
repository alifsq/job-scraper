from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db
from app.modules.matching.repository import MatchingRepository
from app.modules.matching.service import MatchingService


def get_matching_service(
    session: AsyncSession = Depends(get_db),
) -> MatchingService:
    repository = MatchingRepository(session)

    return MatchingService(
        repository=repository,
    )
