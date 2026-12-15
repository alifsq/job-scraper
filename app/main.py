from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn
from app.core.database import get_db
from app.core.config import settings
from app.modules.jobs.routes import router as jobs_router
from app.modules.companies.routes import router as companies_router
from app.modules.sources.routes import router as sources_router
from app.modules.scraper.routes import router as scraper_router
from app.modules.resumes.routes import router as resumes_router
from app.modules.skills.routes import router as skills_router
from app.modules.matching.routes import router as matching_router

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.include_router(jobs_router, prefix=settings.api_v1_prefix)
app.include_router(companies_router, prefix=settings.api_v1_prefix)
app.include_router(sources_router, prefix=settings.api_v1_prefix)
app.include_router(scraper_router, prefix=settings.api_v1_prefix)
app.include_router(resumes_router, prefix=settings.api_v1_prefix)
app.include_router(skills_router, prefix=settings.api_v1_prefix)
app.include_router(matching_router, prefix=settings.api_v1_prefix)


@app.get("/")
def root():
    return {"message": "server ative"}


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    await db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "database": "connected",
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_env == "development",
    )
