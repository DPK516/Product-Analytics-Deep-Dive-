"""Thin MySQL helpers: engine creation, running .sql files, running named queries."""
import re
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

from . import config


def get_engine(with_database: bool = True):
    db = f"/{config.DB_NAME}" if with_database else ""
    url = (
        f"mysql+pymysql://{config.DB_USER}:{config.DB_PASSWORD}"
        f"@{config.DB_HOST}:{config.DB_PORT}{db}?charset=utf8mb4"
    )
    return create_engine(url, pool_pre_ping=True)


def _statements(sql: str):
    """Split a SQL script into statements (files must not contain ';' inside strings)."""
    lines = [ln for ln in sql.splitlines() if not ln.strip().startswith("--")]
    for stmt in "\n".join(lines).split(";"):
        if stmt.strip():
            yield stmt.strip()


def run_sql_file(engine, path) -> None:
    """Execute every statement of a .sql file (DDL / table builds)."""
    sql = Path(path).read_text(encoding="utf-8")
    with engine.begin() as conn:
        for stmt in _statements(sql):
            conn.execute(text(stmt))


def load_named_queries(path) -> dict:
    """Parse a .sql file where each query is preceded by a `-- name: xyz` marker."""
    content = Path(path).read_text(encoding="utf-8")
    parts = re.split(r"^--\s*name:\s*(\w+)\s*$", content, flags=re.MULTILINE)
    # parts = [preamble, name1, body1, name2, body2, ...]
    return {parts[i]: parts[i + 1].strip().rstrip(";") for i in range(1, len(parts), 2)}


def read_sql(engine, sql: str) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


def run_named_queries(engine, sql_file) -> dict:
    """Run every named query in a file and return {name: DataFrame}."""
    return {name: read_sql(engine, q) for name, q in load_named_queries(sql_file).items()}
