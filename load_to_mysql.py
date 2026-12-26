import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
data = pd.read_csv("jobs_clean.csv", encoding="utf-8-sig")


def clean(value):              # empty cells become NULL in MySQL
    return None if pd.isna(value) else str(value).strip()


db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("MYSQL_PASSWORD"),
    database="job_market",
)
cur = db.cursor()

cur.execute("DROP TABLE IF EXISTS job_skills")
cur.execute("DROP TABLE IF EXISTS jobs")
cur.execute("""
    CREATE TABLE jobs (
        job_id INT PRIMARY KEY,
        company VARCHAR(200),
        source VARCHAR(50),
        job_title VARCHAR(255),
        role VARCHAR(50),
        level VARCHAR(50),
        city VARCHAR(50),
        min_experience DECIMAL(4,1),
        salary VARCHAR(255),
        url TEXT
    )
""")
cur.execute("""
    CREATE TABLE job_skills (
        job_id INT,
        skill VARCHAR(150),
        PRIMARY KEY (job_id, skill),
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
    )
""")

columns = ["company", "source", "job_title", "role", "level", "city",
           "min_experience_years", "salary", "url"]
for _, row in data.iterrows():
    job_id = int(row["job_id"])
    cur.execute(
        "INSERT INTO jobs VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [job_id] + [clean(row[c]) for c in columns],
    )
    for skill in str(clean(row["skills"]) or "").split(","):
        if skill.strip():
            cur.execute("INSERT IGNORE INTO job_skills VALUES (%s, %s)",
                        (job_id, skill.strip()[:150]))

db.commit()
print("Loaded jobs:", len(data))
db.close()