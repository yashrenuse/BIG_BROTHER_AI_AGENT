import json
import os
import pandas as pd

def recommend_for_user(username):
    try:
        user_path = f"app/users/{username}.json"
        with open(user_path) as f:
            user = json.load(f)

        if user['mode'].lower() == 'non-skilled':
            return  # skip skilled matching

        with open("app/jobs/scraped_jobs.json") as f:
            gigs = json.load(f)

        prefs = user.get("preferences", [])
        plan = user.get("plan", "free")  # default

        matched = []
        for job in gigs:
            if any(p.lower() in job['title'].lower() for p in prefs):
                matched.append(job)

        if not matched:
            print(f"❌ No matches for {username}")
            return

        # Limit by plan
        limit = 1 if plan == "free" else (3 if plan == "pro" else 999)
        matched = matched[:limit]

        os.makedirs("app/recommendations", exist_ok=True)
        path = f"app/recommendations/{username}_recommendations.csv"
        pd.DataFrame(matched).to_csv(path, index=False)
        print(f"✅ Saved {len(matched)} matches for user {username}")

    except Exception as e:
        print(f"❌ Error: {e}")
