import asyncio
import httpx
import os
import sys
from dotenv import load_dotenv

# Load environmental variables
load_dotenv()

# Jooble API Endpoint format:
# POST https://jooble.org/api/people/{api_key}
JOOBLE_BASE_URL = "https://jooble.org/api/people"

async def fetch_jooble_jobs(keywords: str, location: str) -> dict:
    """
    Fetches job listings from Jooble API.

    Args:
        keywords (str): Keywords like "Full Stack Engineer"
        location (str): Location like "Canada" or "Saskatoon"

    Returns:
        dict: Parsed JSON response.
    """
    api_key = os.getenv("JOOBLE_API_KEY")

    if not api_key:
        print("WARNING: JOOBLE_API_KEY not found in .env.", file=sys.stderr)
        print("Please register a free key at: https://jooble.org/api/about", file=sys.stderr)
        print("For demo purposes, we will return a mock response structure.", file=sys.stderr)
        
        # Graceful degradation with mock data to keep the spike runnable
        return {
            "jobs": [
                {
                    "title": "Senior Backend Developer (FastAPI/React)",
                    "company": "Canadian Startup Group",
                    "location": "Remote, Canada",
                    "salary": "$125,000 - $145,000 CAD",
                    "link": "https://jooble.org/desc/mock-job-1",
                    "snippet": "We are seeking a senior python engineer to scale our Core APIs using FastAPI...",
                    "updated": "2026-05-18"
                },
                {
                    "title": "Software Systems Architect",
                    "company": "Saskatoon Mining Corporation",
                    "location": "Saskatoon, SK",
                    "salary": "Competitive",
                    "link": "https://jooble.org/desc/mock-job-2",
                    "snippet": "Join our Saskatoon engineering headquarters to modernize backend workflows...",
                    "updated": "2026-05-17"
                }
            ]
        }

    url = f"{JOOBLE_BASE_URL}/{api_key}"
    payload = {
        "keywords": keywords,
        "location": location
    }

    print(f"Requesting Jooble POST API: {url} with body {payload}")
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.post(url, json=payload, headers={"Content-Type": "application/json"})
        
        if response.status_code != 200:
            print(f"Error: Jooble API returned status code {response.status_code}", file=sys.stderr)
            print(f"Response: {response.text}", file=sys.stderr)
            return {}
            
        return response.json()


async def main():
    print("=== Jooble API PoC ===")
    
    keywords = "Full Stack Engineer"
    location = "Canada"
    
    result = await fetch_jooble_jobs(keywords, location)
    jobs = result.get("jobs", [])
    
    print(f"\nFetched {len(jobs)} jobs successfully:\n")
    for idx, job in enumerate(jobs):
        company = job.get("company", "Unknown Company")
        loc = job.get("location", "Unknown Location")
        salary = job.get("salary", "Not listed")
        
        print(f"[{idx + 1}] {job.get('title')}")
        print(f"    Company : {company}")
        print(f"    Location: {loc}")
        print(f"    Salary  : {salary}")
        print(f"    Jooble  : {job.get('link')}")
        print(f"    Snippet : {job.get('snippet')[:120]}...")
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())
