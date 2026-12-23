# Aviation SQL Copilot

Ask questions about Indian domestic aviation in plain English. An AI agent writes the SQL, checks that it is safe, fixes its own errors, and explains the answer with a chart.

**Live app:** https://aviation-sql-copilot-1217.streamlit.app

**Project report:** [Black Box Analytics Report (PDF)](reports/Black_Box_Analytics_Report.pdf)

## Demo

https://github.com/user-attachments/assets/2bddcf12-7b5b-4b2e-84ff-bf526ce2aa2c

![Aviation SQL Copilot](docs/images/app.png)

## Why I built it

In my earlier project, [India Domestic Aviation Analytics](https://github.com/AnjaliiMishra/india-aviation-analytics), I built a SQLite star schema from DGCA monthly reports and answered business questions with SQL and Tableau. This project lets someone who doesn't know SQL ask those same questions directly.

## How it works

The agent is built with LangGraph as a small graph:

1. **Load schema**: reads the tables, columns and sample rows of the database
2. **Write SQL**: Gemini writes one SQLite query for the question
3. **Check and run**: only read-only `SELECT` queries are allowed; the database is opened in read-only mode
4. **Retry on errors**: if the query fails or returns no rows, the agent rewrites it (up to 2 retries)
5. **Answer**: explains the result in plain English with the key numbers; if the data can't answer the question, it says so instead of guessing

## Results

I tested the agent on 20 questions with known answers, checked against my SQL from the earlier project (market share, on-time performance, cancellations, complaints, passengers and load factor).

| Metric                        | Result        |
| ----------------------------- | ------------- |
| Correct answers               | 20 / 20      |
| Average response time (local) | 2.4 s seconds |

The test is in [`tests/eval.py`](tests/eval.py) and full results are in [`tests/results.csv`](tests/results.csv).

## Example questions

- Which airline had the highest market share in October 2026?
- Which airline had the worst on-time performance in October 2026?
- How did IndiGo's market share change each month in 2026?
- Which airline had the most complaints per 10,000 passengers in October 2026?

## Data

DGCA monthly domestic traffic reports, January to October 2026, cleaned and validated in my earlier project (29 automated checks) and stored as a SQLite star schema.

## Project structure

```
aviation-sql-copilot/
├── app/
│   ├── agent.py            # LangGraph agent: write SQL, check, retry, answer
│   ├── db.py               # read-only database access and schema reader
│   ├── ask.py              # first simple version (no retries)
│   └── streamlit_app.py    # web app
├── data/
│   └── aviation.db         # SQLite star schema (DGCA data)
├── docs/
│   ├── requirements.md     # problem, users, success criteria
│   └── images/app.png
├── tests/
│   ├── eval.py             # 20-question accuracy test
│   └── results.csv
└── requirements.txt
```

## Run it locally

```bash
git clone https://github.com/AnjaliiMishra/aviation-sql-copilot.git
cd aviation-sql-copilot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file with your free Gemini API key from Google AI Studio:

```
GOOGLE_API_KEY=your_key_here
```

Then run:

```bash
streamlit run app/streamlit_app.py
python tests/eval.py
```

## Limitations

- The test set has 20 fairly direct questions; harder multi-step questions may need better prompts.
- Data covers only January to October 2026 and domestic flights.
- The live app uses a free API key, so it may pause briefly under heavy use.

## Tools

Python, LangGraph, LangChain, Gemini API, SQLite, Streamlit, Plotly, pandas

## Author

**Anjali Mishra**: [LinkedIn](https://www.linkedin.com/in/anjali-mishra-data) · [GitHub](https://github.com/AnjaliiMishra) · [Tableau Public](https://public.tableau.com/app/profile/anjali.mishra2889)
