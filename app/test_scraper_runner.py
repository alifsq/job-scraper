
import asyncio

from app.modules.scraper.runner import ScraperRunner
from app.modules.scraper.adapters.jobspy import JobSpyAdapter


async def main():
    runner = ScraperRunner()
    adapter = JobSpyAdapter()

    jobs = await runner.run(
        adapter,
        search_term="Backend Developer",
        location="Jakarta, Indonesia",
        site_names=["indeed", "linkedin"],
        results_wanted=20,
        hours_old=72,
    )

    print(f"\nTotal unique jobs: {len(jobs)}")

    for job in jobs:
        print("=" * 50)
        print(f"Title: {job.title}")
        print(f"Company: {job.company_name}")
        print(f"Location: {job.location}")
        print(f"URL: {job.original_url}")


if __name__ == "__main__":
    asyncio.run(main())
