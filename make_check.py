import pandas as pd

raw = pd.read_csv("jobs_raw.csv", encoding="utf-8-sig")
ai = pd.read_csv("jobs_extracted.csv", encoding="utf-8-sig")

check = raw[["job_id", "job_description"]].merge(ai, on="job_id")
check = check.sample(n=min(20, len(check)), random_state=1).sort_values("job_id")

# empty columns for you to fill with Yes or No
for column in ["title_ok", "city_ok", "skills_ok", "experience_ok", "salary_ok", "notes"]:
    check[column] = ""

check.to_excel("accuracy_check.xlsx", index=False)
print("Created accuracy_check.xlsx with", len(check), "jobs")