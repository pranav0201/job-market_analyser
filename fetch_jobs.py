import os
import time
from datetime import date

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

TITLES = ["MIS executive", "reporting analyst", "data analyst",
          "operations analyst", "business analyst"]
CITIES = ["Delhi", "Noida", "Gurgaon", "Hyderabad", "Pune"]
FILE = "jobs_raw.csv"
COLUMNS = ["job_id", "date_collected", "source", "company",
           "job_title", "city", "job_description", "url"]

# keep jobs we already have, and add only new ones
if os.path.exists(FILE):
    old = pd.read_csv(FILE, encoding="utf-8-sig").reindex(columns=COLUMNS)
    jobs = old.dropna(subset=["job_id"]).to_dict("records")
else:
    jobs = []

seen = {(str(j["company"]).lower(), str(j["job_title"]).lower(), str(j["city"]).lower())
        for j in jobs}
next_id = max([int(j["job_id"]) for j in jobs], default=0) + 1
added = 0

for title in TITLES:
    for city in CITIES:
        response = requests.get(
            "https://api.adzuna.com/v1/api/jobs/in/search/1",
            params={
                "app_id": os.getenv("ADZUNA_APP_ID"),
                "app_key": os.getenv("ADZUNA_APP_KEY"),
                "what": title,
                "where": city,
                "max_days_old": 30,
                "results_per_page": 5,
            },
            timeout=30,
        )
        if response.status_code != 200:
            print("Problem:", response.status_code, title, city)
            time.sleep(3)
            continue

        results = response.json().get("results", [])
        print(title, "|", city, "|", len(results), "found")

        for item in results:
            company = item.get("company", {}).get("display_name", "")
            job_title = item.get("title", "")
            place = item.get("location", {}).get("display_name", city)
            key = (company.lower(), job_title.lower(), place.lower())
            if key in seen:            # skip duplicates
                continue
            seen.add(key)
            jobs.append({
                "job_id": next_id,
                "date_collected": date.today().isoformat(),
                "source": "Adzuna",
                "company": company,
                "job_title": job_title,
                "city": place,
                # title and place go in the text so the AI can read them
                "job_description": f"Title: {job_title}\nLocation: {place}\n"
                                   f"Description: {item.get('description', '')}",
                "url": item.get("redirect_url", ""),
            })
            next_id += 1
            added += 1

        time.sleep(3)                  # stay within the free limit

pd.DataFrame(jobs, columns=COLUMNS).to_csv(FILE, index=False, encoding="utf-8-sig")
print("New jobs added:", added, "| Total:", len(jobs))