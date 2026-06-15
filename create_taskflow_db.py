r"""
One-off helper: create a separate `taskflow` database inside an existing
PostgreSQL server (e.g. your existing Render free Postgres instance).

Run it locally with the project's virtualenv (which has psycopg2):

    .\.venv\Scripts\python create_taskflow_db.py

It will prompt you to paste the **External Database URL** of your existing
Render database. Nothing is stored or sent anywhere — it just connects and
runs `CREATE DATABASE taskflow`.

You can delete this file afterwards; it is not part of the app.
"""
import sys

import psycopg2
from psycopg2 import errors

NEW_DB_NAME = "taskflow"


def main():
    url = input("Paste your EXTERNAL Database URL: ").strip()
    if not url:
        print("No URL provided. Aborting.")
        sys.exit(1)

    # Render requires SSL for external connections.
    if "sslmode=" not in url:
        url += ("&" if "?" in url else "?") + "sslmode=require"

    try:
        conn = psycopg2.connect(url)
    except Exception as exc:  # noqa: BLE001
        print(f"Could not connect: {exc}")
        sys.exit(1)

    # CREATE DATABASE cannot run inside a transaction block.
    conn.autocommit = True
    cur = conn.cursor()
    try:
        cur.execute(f'CREATE DATABASE "{NEW_DB_NAME}"')
        print(f"✅ Created database '{NEW_DB_NAME}'.")
    except errors.DuplicateDatabase:
        print(f"ℹ️  Database '{NEW_DB_NAME}' already exists — nothing to do.")
    finally:
        cur.close()
        conn.close()

    print(
        "\nNext: build your web service DATABASE_URL by taking the "
        "INTERNAL Database URL and replacing the database name at the end "
        f"with '/{NEW_DB_NAME}'."
    )


if __name__ == "__main__":
    main()
