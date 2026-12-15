import asyncio

from app.core.database import SessionLocal
from app.modules.scraper.adapters import get_adapter
from app.modules.scraper.runner import ScraperRunner
from app.modules.sources.repository import JobSourceRepository



async def main():
    async with SessionLocal() as session:
        source_repo = JobSourceRepository(session)
        sources = await source_repo.get_active()

        runner = ScraperRunner(session)
        for source in sources:
            adapter = get_adapter(source.source_type)
            result = await runner.run_source(source, adapter)
            print(result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())