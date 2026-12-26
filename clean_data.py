import re
import pandas as pd

jobs = pd.read_csv("jobs_extracted.csv", encoding="utf-8-sig")
raw = pd.read_csv("jobs_raw.csv", encoding="utf-8-sig")
raw = raw.reindex(columns=["job_id", "company", "source", "city", "url"])
raw = raw.rename(columns={"city": "raw_city"})
jobs = jobs.merge(raw, on="job_id", how="left")

# titles containing these words are not the jobs we want
UNWANTED = (r"\b(manager|accountant|architect|engineer|consultant|telecalling|"
            r"coordinator|account head|financial analyst|record to report)\b")


def role(title):
    t = str(title).lower()
    if re.search(UNWANTED, t):
        return "Other"
    if re.search(r"\bmis\b", t):
        return "MIS"
    if "report" in t and "analyst" in t:
        return "Reporting Analyst"
    if "data" in t and "analy" in t:
        return "Data Analyst"
    if "business" in t and "analyst" in t:
        return "Business Analyst"
    if "operations" in t and "analyst" in t:
        return "Operations Analyst"
    return "Other"


def level(row):
    if re.search(r"\b(senior|sr|lead|principal)\b", str(row["job_title"]).lower()):
        return "Senior"
    years = row["min_experience_years"]
    if pd.isna(years):
        return "Not stated"
    return "Entry (0-2 years)" if years <= 2 else "Experienced (3+ years)"


def city(row):
    for text in (str(row["city"]).lower(), str(row["raw_city"]).lower()):
        for word, name in [("noida", "Noida"), ("gurgaon", "Gurugram"),
                           ("gurugram", "Gurugram"), ("hyderabad", "Hyderabad"),
                           ("pune", "Pune"), ("delhi", "Delhi")]:
            if word in text:
                return name
    return "Other"


# different spellings of one skill become one name
SKILL_RULES = [(r"\bexcel\b", "Excel"), (r"power\s?bi\b", "Power BI"),
               (r"sql", "SQL"), (r"\bpython\b", "Python"),
               (r"\btableau\b", "Tableau"), (r"communication", "Communication"),
               (r"^(data analysis|data analytics|analytical skills?)$", "Data Analysis")]


def clean_skills(text):
    if pd.isna(text):
        return ""
    found = []
    for skill in str(text).split(","):
        skill = skill.strip()
        for pattern, name in SKILL_RULES:
            if re.search(pattern, skill.lower()):
                skill = name
                break
        if skill and skill.lower() not in [f.lower() for f in found]:
            found.append(skill)
    return ", ".join(found)


jobs["role"] = jobs["job_title"].apply(role)
jobs["level"] = jobs.apply(level, axis=1)
jobs["city"] = jobs.apply(city, axis=1)
jobs["skills"] = jobs["skills"].apply(clean_skills)

removed = jobs[jobs["role"] == "Other"]
kept = jobs[jobs["role"] != "Other"].drop(columns=["raw_city"])
kept.to_csv("jobs_clean.csv", index=False, encoding="utf-8-sig")
removed[["job_id", "job_title"]].to_csv("jobs_removed.csv", index=False, encoding="utf-8-sig")

print("Kept:", len(kept), "| Removed:", len(removed))
print(kept["role"].value_counts())
print(kept["level"].value_counts())