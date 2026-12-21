import re
import sys

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from db import get_schema, run_query

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)

BLOCKED_WORDS = ["insert", "update", "delete", "drop", "alter", "create", "attach", "pragma"]


def clean_sql(text):
    """Remove ``` code fences if the model adds them."""
    text = text.strip()
    text = re.sub(r"^```(?:sql)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return text


def is_safe(sql):
    """Allow only read queries (SELECT or WITH)."""
    s = sql.strip().lower()
    if not (s.startswith("select") or s.startswith("with")):
        return False
    return not any(re.search(rf"\b{word}\b", s) for word in BLOCKED_WORDS)


def ask(question):
    schema = get_schema()

    sql_prompt = f"""You are an expert SQLite analyst.
Write ONE SQLite query that answers the question, using only the tables and columns below.
Return only the SQL query. No explanation, no markdown.

Database schema:
{schema}

Question: {question}
SQL:"""

    sql = clean_sql(llm.invoke(sql_prompt).text)
    print("\nSQL written by Gemini:\n" + sql)

    if not is_safe(sql):
        print("\nBlocked: only read-only SELECT queries are allowed.")
        return

    columns, rows = run_query(sql)
    print("\nResult:")
    print(columns)
    for row in rows[:20]:
        print(row)

    answer_prompt = f"""Question: {question}
SQL result columns: {columns}
SQL result rows: {rows[:50]}

Answer the question in 1-2 plain English sentences, using only these results."""

    answer = llm.invoke(answer_prompt).text
    print("\nAnswer:\n" + answer)


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which airline had the highest market share in October 2026?"
    ask(question)