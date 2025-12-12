import requests
from bs4 import BeautifulSoup
import json
import os

def discover_sites(keywords):
    if type(keywords) is str:
        keywords = [keywords]

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    found_sites = []

    for keyword in keywords:
        query = f"{keyword} site:naukri.com OR site:internshala.com OR site:linkedin.com OR site:indeed.com"
        print(f"🔍 Searching Google for: {query}")
        url = f"https://www.google.com/search?q={query}"
        res = requests.get(url, headers=headers)

        soup = BeautifulSoup(res.text, "html.parser")
        for link in soup.select("a"):
            href = link.get("href")
            if href and "http" in href and "google.com" not in href:
                real_url = href.split("&")[0].replace("/url?q=", "")
                if any(site in real_url for site in ["naukri", "internshala", "linkedin", "indeed"]):
                    found_sites.append(real_url)

    os.makedirs("app/sites", exist_ok=True)
    with open("app/sites/discovered_sites.json", "w") as f:
        json.dump(list(set(found_sites)), f, indent=2)

    print(f"✅ Discovered {len(found_sites)} job-related websites.")
