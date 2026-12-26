# Job Market Analyser

Which analyst roles and skills are Indian employers asking for? This project collects recent job listings, uses AI to pull out the details, and shows the results in a dashboard.

![Dashboard](dashboard.png)

## How it works
1. `fetch_jobs.py` collects listings for analyst roles in Delhi, Noida, Gurugram, Hyderabad and Pune (Adzuna API)
2. `extract.py` uses the Gemini API to extract title, city, skills, experience and salary
3. `clean_data.py` removes unrelated jobs, groups roles and standardises city and skill names (pandas)
4. `load_to_mysql.py` loads the data into two related MySQL tables
5. Power BI shows jobs by role, city, level and skill
6. `agent.py` answers questions in English by writing and running SQL

## Results (December 2026)
- 90 listings collected, 70 kept after cleaning
- Business Analyst and Data Analyst had the most listings (20 each)
- AI extraction check on 20 jobs: title, city, experience and salary 100%, skills 85%. The check was AI-assisted, and none of the 20 texts mentioned a salary.

## Limitations
- Adzuna returns only a short part of each description, so skills and experience are often missing
- Experience level is "Not stated" for 42 of 70 jobs
- A small sample from one source, so it does not represent the whole market

## Run it
1. `pip install -r requirements.txt`
2. Create a MySQL database named `job_market`
3. Add a `.env` file with `GEMINI_API_KEY`, `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` and `MYSQL_PASSWORD`
4. Run `fetch_jobs.py`, `extract.py`, `clean_data.py`, `load_to_mysql.py`, then `agent.py`

Built as a learning project with AI assistance. Job data from Adzuna.
