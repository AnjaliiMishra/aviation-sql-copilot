"""Accuracy test for the Aviation SQL Copilot.

Each test has a question and the answer we know is correct (from Project 1).
A test passes if the expected airline name and/or number appears in the agent's result rows.
"""
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

from agent import agent  # noqa: E402

DEFAULT_TOLERANCE = 0.15   # how close a number must be to count as correct
PAUSE_SECONDS = 4          # wait between questions so we stay under the free API limit

TESTS = [
    # Market share
    {"q": "Which airline had the highest market share in October 2026?", "text": "IndiGo", "num": 66.2},
    {"q": "What was IndiGo's market share in January 2026?", "num": 63.6},
    {"q": "What was Akasa Air's market share in October 2026?", "num": 6.7},
    {"q": "What was SpiceJet's market share in October 2026?", "num": 1.0},
    {"q": "What was SpiceJet's market share in January 2026?", "num": 3.9},
    {"q": "What was Air India Group's market share in October 2026?", "num": 24.5},
    # On-time performance
    {"q": "Which airline had the worst on-time performance in October 2026?", "text": "SpiceJet", "num": 19.3},
    {"q": "Which airline had the best on-time performance in October 2026?", "text": "IndiGo", "num": 86.5},
    {"q": "What was Akasa Air's on-time performance in October 2026?", "num": 85.9},
    {"q": "What was Alliance Air's on-time performance in October 2026?", "num": 56.7},
    # Cancellations
    {"q": "Which airline had the highest cancellation rate in October 2026?", "text": "SpiceJet", "num": 18.0},
    {"q": "What was IndiGo's cancellation rate in October 2026?", "num": 0.4},
    # Complaints
    {"q": "Which airline had the most complaints per 10,000 passengers in October 2026?", "text": "Alliance", "num": 110.2},
    {"q": "How many complaints per 10,000 passengers did IndiGo get in October 2026?", "num": 0.8},
    {"q": "What was the industry-wide complaints per 10,000 passengers in January 2026?", "num": 6.01, "tol": 0.02},
    {"q": "What was the industry-wide complaints per 10,000 passengers in October 2026?", "num": 2.04, "tol": 0.02},
    {"q": "How many passenger complaints were there in total in January 2026?", "num": 9158, "tol": 0},
    {"q": "How many passenger complaints were there in total in October 2026?", "num": 2709, "tol": 0},
    # Traffic and load factor
    {"q": "How many domestic passengers, in lakh, flew in October 2026?", "num": 133.0, "tol": 0.2},
    {"q": "What was the overall passenger load factor in October 2026?", "num": 80.2},
]


def all_values(rows):
    return [value for row in rows for value in row]


def check(test, rows):
    """Return (passed, reason)."""
    values = all_values(rows)
    if not values:
        return False, "no rows returned"

    if "text" in test:
        if not any(test["text"].lower() in str(v).lower() for v in values):
            return False, f"expected '{test['text']}' not found"

    if "num" in test:
        tol = test.get("tol", DEFAULT_TOLERANCE)
        numbers = [v for v in values if isinstance(v, (int, float))]
        if not any(abs(n - test["num"]) <= tol for n in numbers):
            return False, f"expected {test['num']} not found (got {numbers[:5]})"

    return True, "ok"


def main():
    results = []
    passed_count = 0

    for i, test in enumerate(TESTS, start=1):
        start = time.time()
        try:
            out = agent.invoke({"question": test["q"]})
            rows = out.get("rows") or []
            passed, reason = check(test, rows)
            sql = out.get("sql", "")
            answer = out.get("answer", "")
            attempts = out.get("attempts")
        except Exception as e:
            passed, reason, sql, answer, attempts = False, f"error: {e}", "", "", None
        seconds = round(time.time() - start, 1)

        passed_count += passed
        mark = "PASS" if passed else "FAIL"
        print(f"[{i:02d}/{len(TESTS)}] {mark}  {test['q']}")
        if not passed:
            print(f"         reason: {reason}")

        results.append({
            "id": i,
            "question": test["q"],
            "expected": f"{test.get('text', '')} {test.get('num', '')}".strip(),
            "passed": passed,
            "reason": reason,
            "attempts": attempts,
            "seconds": seconds,
            "answer": answer,
            "sql": sql,
        })
        time.sleep(PAUSE_SECONDS)

    total = len(TESTS)
    avg_time = sum(r["seconds"] for r in results) / total
    print("\n" + "=" * 50)
    print(f"Score: {passed_count}/{total}  ({passed_count / total:.0%})")
    print(f"Average response time: {avg_time:.1f}s")
    print("=" * 50)

    out_path = ROOT / "tests" / "results.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved details to {out_path}")


if __name__ == "__main__":
    main()
    