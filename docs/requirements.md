\# Requirements: Aviation SQL Copilot



\## Problem

Business users (route planners, airline analysts, ops managers) have questions about Indian domestic aviation data, but they don't write SQL. Today they wait for an analyst to write each query. This copilot lets them ask in plain English and get a checked answer in seconds.



\## Users

\- Business users with no SQL knowledge who want quick answers

\- Analysts who want a first-draft query they can review and edit



\## Data

SQLite database (aviation.db) built in my earlier project, India Domestic Aviation Analytics.

Source: DGCA monthly domestic traffic reports, January to October 2026.

Covers passengers, market share, load factor, on-time performance, cancellations and complaints by airline and month.



\## What the copilot must do

1\. Accept a question in plain English

2\. Read the database schema and write a SQL query

3\. Check the query before running it: SELECT only, valid tables and columns

4\. Run the query and fix it automatically if it fails (up to 2 retries)

5\. Answer in plain English, show the SQL used, and show a chart when it helps

6\. Say clearly when a question can't be answered from this data



\## Example questions it should answer

1\. Which airline had the highest market share in October 2026?

2\. How did IndiGo's market share change from January to October?

3\. Which airline had the worst on-time performance in October?

4\. What was the average load factor across all airlines each month?

5\. Which airline had the most complaints per 10,000 passengers?



\## Safety rules

\- Read-only: the copilot can never run INSERT, UPDATE, DELETE or DROP

\- The API key is stored in a .env file and never committed to GitHub



\## How I will measure success

\- A test set of 20 questions with known correct answers (checked against my SQL from Project 1)

\- Target: at least 17 of 20 correct (85% accuracy)

\- Each answer returned in under 10 seconds



\## Tools

Python, LangGraph, Gemini API, SQLite, Streamlit, Plotly

