import re
import sys
from typing import TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from db import get_schema, run_query

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)

MAX_RETRIES = 2
BLOCKED_WORDS = ["insert", "update", "delete", "drop", "alter", "create", "attach", "pragma"]


class State(TypedDict, total=False):
    question: str
    schema: str
    sql: str
    error: str
    columns: list
    rows: list
    attempts: int
    answer: str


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


# ---------- Graph nodes ----------

def load_schema(state):
    return {"schema": get_schema(), "attempts": 0, "error": ""}


def write_sql(state):
    fix_note = ""
    if state.get("error"):
        fix_note = f"""
Your previous query was:
{state.get('sql', '')}
It failed with this problem:
{state['error']}
Write a corrected query."""

    prompt = f"""You are an expert SQLite analyst for Indian domestic aviation data.
Write ONE SQLite query that answers the question, using only the tables and columns below.

Rules:
- Always return the numbers used to answer (for example market share or OTP), not just names.
- Prefer the view v_monthly_airline when it has the columns you need.
- month_id is in YYYYMM format, for example 202610 means October 2026.
- When ranking or finding the best/worst, exclude missing values with: column IS NOT NULL.
- Return only the SQL query. No explanation, no markdown.

Database schema:
{state['schema']}

Question: {state['question']}
{fix_note}
SQL:"""

    sql = clean_sql(llm.invoke(prompt).text)
    return {"sql": sql, "attempts": state["attempts"] + 1}


def check_and_run(state):
    sql = state["sql"]
    if not is_safe(sql):
        return {"error": "Only read-only SELECT queries are allowed.", "columns": [], "rows": []}
    try:
        columns, rows = run_query(sql)
    except Exception as e:
        return {"error": f"SQL error: {e}", "columns": [], "rows": []}
    if not rows:
        return {"error": "The query ran but returned no rows. Check names and month_id filters.",
                "columns": [], "rows": []}
    return {"error": "", "columns": columns, "rows": rows}


def write_answer(state):
    prompt = f"""Question: {state['question']}
SQL result columns: {state['columns']}
SQL result rows: {state['rows'][:50]}

Answer the question in 1-2 plain English sentences, using only these results.
Include the key numbers, rounded to 1 decimal place."""
    return {"answer": llm.invoke(prompt).text}


def give_up(state):
    return {"answer": "Sorry, I couldn't answer that from this data. "
                      f"Last problem: {state['error']}"}


def route(state):
    if not state["error"]:
        return "ok"
    if state["attempts"] <= MAX_RETRIES:
        return "retry"
    return "give_up"


# ---------- Build the graph ----------

graph = StateGraph(State)
graph.add_node("load_schema", load_schema)
graph.add_node("write_sql", write_sql)
graph.add_node("check_and_run", check_and_run)
graph.add_node("write_answer", write_answer)
graph.add_node("give_up", give_up)

graph.set_entry_point("load_schema")
graph.add_edge("load_schema", "write_sql")
graph.add_edge("write_sql", "check_and_run")
graph.add_conditional_edges(
    "check_and_run",
    route,
    {"ok": "write_answer", "retry": "write_sql", "give_up": "give_up"},
)
graph.add_edge("write_answer", END)
graph.add_edge("give_up", END)

agent = graph.compile()


def ask(question):
    result = agent.invoke({"question": question})
    print("\nSQL used:\n" + result.get("sql", ""))
    print(f"\nAttempts: {result.get('attempts')}")
    print("\nResult:")
    print(result.get("columns"))
    for row in (result.get("rows") or [])[:20]:
        print(row)
    print("\nAnswer:\n" + result["answer"])
    return result


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Which airline had the highest market share in October 2026?"
    ask(question)