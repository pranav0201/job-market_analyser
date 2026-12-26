import os
import time
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from pydantic import BaseModel

MODEL = "gemini-3.5-flash-lite"
INPUT_FILE = "jobs_raw.csv"
OUTPUT_FILE = "jobs_extracted.csv"


class Job(BaseModel):          # the details we want from every job
    job_title: str
    city: str
    skills: list[str]
    min_experience_years: float | None
    salary: str | None


load_dotenv()
client = genai.Client()

jobs = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
jobs = jobs.dropna(subset=["job_id", "job_description"])

# if we ran this before, keep old results and skip those jobs
results = []
if os.path.exists(OUTPUT_FILE):
    results = pd.read_csv(OUTPUT_FILE, encoding="utf-8-sig").to_dict("records")
done = {str(r["job_id"]) for r in results}

for _, row in jobs.iterrows():
    job_id = str(row["job_id"])
    if job_id in done:
        continue

    prompt = (
        "Extract details from this job description. "
        "Use only what is written. If something is missing, leave it empty.\n\n"
        + str(row["job_description"])
    )

    for attempt in range(3):   # try up to 3 times
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json", "response_schema": Job},
            )
            data = response.parsed.model_dump()
            data["skills"] = ", ".join(data["skills"])
            results.append({"job_id": job_id, **data})
            pd.DataFrame(results).to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
            print("Done:", job_id, data["job_title"])
            break
        except errors.APIError as e:
            if e.code not in (429, 500, 503):
                raise          # a real problem, such as a wrong key
            print("Busy, waiting 30 seconds. Job", job_id)
            time.sleep(30)
    else:
        print("Skipped for now:", job_id)

    time.sleep(5)              # go slowly to stay within free limits

print("Finished. Jobs saved:", len(results))