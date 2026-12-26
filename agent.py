import os
import time

import mysql.connector
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

SCHEMA = """
MySQL database about job openings.
Table jobs: job_id, company, source, job_title, role, level, city,
            min_experience, salary, url
  role values: MIS, Reporting Analyst, Data Analyst, Business Analyst, Operations Analyst
  level values: Entry (0-2 years), Experienced (3+ years), Senior, Not stated
  city values: Delhi, Noida, Gurugram, Hyderabad, Pune, Other
Table job_skills: job_id, skill
"""


def ask_ai(prompt):
    for attempt in range(3):
        try:
            return client.models.generate_content(model=MODEL, contents=prompt).text.strip()
        except errors.APIError as e:
            if e.code not in (429, 500, 503) or attempt == 2:
                raise
            print("AI is busy, waiting 20 seconds...")
            time.sleep(20)


def run_query(sql):
    # safety: only reading is allowed
    if not sql.lower().startswith(("select", "with")):
        raise ValueError("Only SELECT queries are allowed")
    db = mysql.connector.connect(host="localhost", user="root",
                                 password=os.getenv("MYSQL_PASSWORD"),
                                 database="job_market")
    try:
        cur = db.cursor()
        cur.execute("SET SESSION TRANSACTION READ ONLY")
        cur.execute(sql)
        names = [c[0] for c in cur.description]
        return names, cur.fetchmany(30)
    finally:
        db.close()


def answer(question):
    problem = ""
    for attempt in range(3):      # the agent can fix its own mistakes
        sql = ask_ai(f"{SCHEMA}\nWrite one MySQL SELECT query to answer: {question}\n"
                     f"Reply with the SQL only.\n{problem}")
        sql = sql.replace("```sql", "").replace("```", "").strip().rstrip(";")
        print("\nSQL:", sql)
        try:
            names, rows = run_query(sql)
        except (ValueError, mysql.connector.Error) as e:
            print("That query failed, trying again:", e)
            problem = f"Your last query was: {sql}\nIt failed with: {e}\nFix it."
            continue
        print("Result:", names, rows)
        return ask_ai(f"Question: {question}\nColumns: {names}\nRows (first 30): {rows}\n"
                      "Answer in 1-3 simple sentences using only these rows.")
    return "Sorry, I could not answer that. Try asking in another way."


print("Ask me about the jobs. Type 'exit' to stop.")
while True:
    question = input("\nYour question: ").strip()
    if question.lower() == "exit":
        break
    if question:
        try:
            print("\nAnswer:", answer(question))
        except errors.APIError as e:
            print("AI service problem:", e.code, "- please try again later.")