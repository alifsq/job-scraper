
from app.modules.scraper.normalizer import JobNormalizer
from app.modules.scraper.schemas import ScrapedJob

job = ScrapedJob(
    title="  Backend   Developer  ",
    company_name="  PT Example   Indonesia ",
    location=" Jakarta   Indonesia ",
    original_url="https://example.com/jobs/123",
)

normalized = JobNormalizer.normalize(job)

print("Title:", normalized.title)
print("Company:", normalized.company_name)
print("Location:", normalized.location)
print("URL:", normalized.original_url)
