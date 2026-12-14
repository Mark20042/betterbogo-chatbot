import logging
from pathlib import Path

import psycopg

from betterbogo_chatbot.config import require_database_url

MIGRATION = "0001_init.sql"


def sql_statements(script: str) -> list[str]:
    statements: list[str] = []
    current: list[str] = []
    for line in script.splitlines():
        if line.strip().startswith("--"):
            continue
        current.append(line)
        if line.strip().endswith(";"):
            statement = "\n".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
    tail = "\n".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def migrate() -> None:
    url = require_database_url()
    script = Path("migrations", MIGRATION).read_text(encoding="utf-8")
    statements = sql_statements(script)
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version text PRIMARY KEY,
                    applied_at timestamptz NOT NULL DEFAULT now()
                )
                """
            )
            cur.execute(
                "SELECT 1 FROM schema_migrations WHERE version = %s",
                (MIGRATION,),
            )
            if cur.fetchone():
                logging.info("migrations already applied")
                return
            for statement in statements:
                cur.execute(statement)
            cur.execute(
                "INSERT INTO schema_migrations (version) VALUES (%s)",
                (MIGRATION,),
            )
    logging.info("migrations applied")
