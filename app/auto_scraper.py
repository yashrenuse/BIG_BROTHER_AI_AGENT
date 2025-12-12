import requests
import json
import os

def dynamic_scraper(preferences):
    all_jobs = []
    skills = [s.lower() for s in preferences]

    # -------- Jobicy API --------
    try:
        res = requests.get("https://jobicy.com/api/v2/remote-jobs", timeout=10)
        data = res.json()
        for job in data.get("jobs", []):
            title = job.get("jobTitle", "").lower()
            desc = (job.get("description") or "").lower()
            link = job.get("url")
            if link and any(skill in title or skill in desc for skill in skills):
                all_jobs.append({"title": job.get("jobTitle"), "link": link})
    except Exception as e:
        print("❌ Jobicy API error:", e)

    # -------- Remotive API --------
    try:
        query = "+".join(skills) or "remote"
        remotive = requests.get(f"https://remotive.com/api/remote-jobs?search={query}", timeout=10).json()
        for job in remotive.get("jobs", []):
            title = job.get("title", "").lower()
            desc = (job.get("description") or "").lower()
            link = job.get("url")
            if link and any(skill in title or skill in desc for skill in skills):
                all_jobs.append({"title": job.get("title"), "link": link})
    except Exception as e:
        print("❌ Remotive API error:", e)

    # -------- Arbeitnow API --------
    try:
        arbeitnow = requests.get("https://api.arbeitnow.com/v1/jobs/", timeout=10).json()
        for job in arbeitnow.get("data", []):
            title = job.get("title", "").lower()
            desc = (job.get("description") or "").lower()
            link = job.get("url")
            if link and any(skill in title or skill in desc for skill in skills):
                all_jobs.append({"title": job.get("title"), "link": link})
    except Exception as e:
        print("❌ Arbeitnow API error:", e)

    # -------- Adzuna API (Optional, needs your app_id & app_key in env or here) --------
    # To use Adzuna, get a free key at https://developer.adzuna.com/overview
    # and set ADZUNA_APP_ID and ADZUNA_API_KEY below or via environment variables.
    ADZUNA_APP_ID = os.environ.get("ADZUNA_APP_ID", "YOUR_APP_ID")
    ADZUNA_API_KEY = os.environ.get("ADZUNA_API_KEY", "YOUR_API_KEY")

    # To ENABLE Adzuna, replace YOUR_APP_ID and YOUR_API_KEY or set env vars above.
    if ADZUNA_APP_ID != "YOUR_APP_ID" and ADZUNA_API_KEY != "YOUR_API_KEY":
        try:
            for skill in skills:
                adzuna_url = (
                    f"https://api.adzuna.com/v1/api/jobs/in/search/1"
                    f"?app_id={ADZUNA_APP_ID}&app_key={ADZUNA_API_KEY}"
                    f"&results_per_page=5&what={skill}"
                )
                adzuna = requests.get(adzuna_url, timeout=10).json()
                for job in adzuna.get("results", []):
                    title = job.get("title", "").lower()
                    desc = (job.get("description") or "").lower()
                    link = job.get("redirect_url")
                    if link and any(skill in title or skill in desc for skill in skills):
                        all_jobs.append({"title": job.get("title"), "link": link})
        except Exception as e:
            print("❌ Adzuna API error:", e)

    # -------- (EXTRA) Add more APIs or RSS feeds here --------
    # Example (pseudocode for another API/RSS):
    # try:
    #     <your new API or feed call and parsing>
    #     for job in ...:
    #         ...
    #         if link and <keyword match logic>:
    #             all_jobs.append({"title": ..., "link": ...})
    # except Exception as e:
    #     print("❌ MyNewAPI error:", e)

    # -------- Deduplicate jobs by link --------
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        if job["link"] not in seen:
            unique_jobs.append(job)
            seen.add(job["link"])

    # Limit to top 10 jobs (or increase for more; adjust as needed)
    unique_jobs = unique_jobs[:10]

    os.makedirs("app/jobs", exist_ok=True)
    with open("app/jobs/scraped_jobs.json", "w") as f:
        json.dump(unique_jobs, f, indent=2)

    print(f"✅ Fetched {len(unique_jobs)} unique jobs from ALL APIs matching user skills.")

# Optional: test by running directly
if __name__ == "__main__":
    # Try with test keywords
    dynamic_scraper(["python", "data", "marketing"])
