import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "aviation.db"


def get_connection():
    # mode=ro opens the database read-only, so no query can change the data
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def get_schema():
    """Return every table's structure plus 3 sample rows, for the LLM to read."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT name, sql FROM sqlite_master "
        "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%'"
    )
    parts = []
    for name, sql in cur.fetchall():
        parts.append(sql + ";")
        rows = cur.execute(f'SELECT * FROM "{name}" LIMIT 3').fetchall()
        parts.append(f"-- sample rows from {name}:")
        for row in rows:
            parts.append(f"-- {row}")
        parts.append("")
    conn.close()
    return "\n".join(parts)


def run_query(sql):
    """Run a query and return (column names, rows)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql)
    columns = [d[0] for d in cur.description]
    rows = cur.fetchall()
    conn.close()
    return columns, rows


if __name__ == "__main__":
    print(get_schema())