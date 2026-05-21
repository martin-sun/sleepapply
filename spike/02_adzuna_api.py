import asyncio
import httpx
import os
import sys
from dotenv import load_dotenv

# Load environmental variables
load_dotenv()

# Adzuna Canada API endpoint format:
# https://api.adzuna.com/v1/api/jobs/ca/search/{page}
ADZUNA_BASE_URL = "https://api.adzuna.com/v1/api/jobs/ca/search"

async def fetch_adzuna_jobs(keywords: str, location: str, page: int = 1) -> dict:
    """
    Fetches job listings from Adzuna Canada API.

    Args:
        keywords (str): Keywords like "Full Stack Engineer"
        location (str): Location like "Remote" or "Saskatoon"
        page (int): Page number (starts at 1)

    Returns:
        dict: Parsed JSON response.
    """
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        print("WARNING: ADZUNA_APP_ID or ADZUNA_APP_KEY not found in .env.", file=sys.stderr)
        print("Please register a free key at: https://developer.adzuna.com/", file=sys.stderr)
        print("For demo purposes, we will return a mock response structure.", file=sys.stderr)
        
        # Graceful degradation with mock data to keep the spike runnable
        return {
            "results": [
                {
                    "title": "Senior Full Stack Engineer (Remote Canada)",
                    "company": {"display_name": "TechFlow Financials"},
                    "location": {"display_name": "Canada (Remote)"},
                    "description": "We are seeking a Senior Full Stack Engineer experienced with Python/FastAPI and React...",
                    "redirect_url": "https://www.adzuna.ca/details/mock-job-1",
                    "salary_min": 130000,
                    "created": "2026-05-20T12:00:00Z"
                },
                {
                    "title": "Backend Python Developer",
                    "company": {"display_name": "Saskatoon Tech Hubs"},
                    "location": {"display_name": "Saskatoon, SK"},
                    "description": "Looking for a Python Developer to join our local Saskatoon team for a hybrid role...",
                    "redirect_url": "https://www.adzuna.ca/details/mock-job-2",
                    "salary_min": 115000,
                    "created": "2026-05-19T09:30:00Z"
                }
            ]
        }

    url = f"{ADZUNA_BASE_URL}/{page}"
    params = {
        "app_id": app_id,
        "app_key": app_key,
        "what": keywords,
        "where": location,
        "results_per_page": 5,
        "content-type": "application/json"
    }

    print(f"Requesting Adzuna Canada API: {url} with params {params}")
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url, params=params)
        
        if response.status_code != 200:
            print(f"Error: Adzuna API returned status code {response.status_code}", file=sys.stderr)
            print(f"Response: {response.text}", file=sys.stderr)
            return {}
            
        return response.json()


async def main():
    print("=== Adzuna Canada API PoC ===")
    
    keywords = "Full Stack Engineer"
    location = "Remote"
    
    result = await fetch_adzuna_jobs(keywords, location)
    jobs = result.get("results", [])
    
    print(f"\nFetched {len(jobs)} jobs successfully:\n")
    for idx, job in enumerate(jobs):
        company = job.get("company", {}).get("display_name", "Unknown Company")
        loc = job.get("location", {}).get("display_name", "Unknown Location")
        salary = f"${job.get('salary_min'):,.0f} CAD" if job.get("salary_min") else "Not listed"
        
        print(f"[{idx + 1}] {job.get('title')}")
        print(f"    Company : {company}")
        print(f"    Location: {loc}")
        print(f"    Salary  : {salary}")
        print(f"    Adzuna  : {job.get('redirect_url')}")
        print(f"    Snippet : {job.get('description')[:120]}...")
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())
