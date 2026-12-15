import asyncio
from jobspy import scrape_jobs


async def main():
    dataframe = await asyncio.to_thread(
        scrape_jobs,
        site_name=["indeed"],
        search_term="Backend Developer",
        location="Jakarta, Indonesia",
        results_wanted=20,
        hours_old=72,
        country_indeed="indonesia",
    )

    print("Total rows:", len(dataframe))
    print("Columns:", dataframe.columns.tolist())

    if not dataframe.empty:
        print(dataframe.head(3).to_dict(orient="records"))


if __name__ == "__main__":
    asyncio.run(main())