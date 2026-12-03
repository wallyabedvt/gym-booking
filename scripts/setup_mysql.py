import argparse
import re
from pathlib import Path

import pymysql
from dotenv import load_dotenv

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_config


load_dotenv()


def identifier(value):
    if not re.fullmatch(r"[A-Za-z0-9_]+", value):
        raise ValueError("MySQL database names may contain only letters, numbers, and underscores")
    return value


def load_sql(connection, path, now):
    sql = Path(path).read_text(encoding="utf-8")
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    with connection.cursor() as cursor:
        # seed.sql uses @now; take it from the app clock, not MySQL's NOW().
        cursor.execute("SET @now = %s", (now,))
        for statement in statements:
            cursor.execute(statement)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-seed", action="store_true")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate the database first (fresh demo data relative to now).",
    )
    parser.add_argument("--database")
    args = parser.parse_args()

    config = get_config()
    database = identifier(args.database or config["MYSQL_DATABASE"])
    root = Path(__file__).resolve().parents[1]

    connection = pymysql.connect(
        host=config["MYSQL_HOST"],
        port=config["MYSQL_PORT"],
        user=config["MYSQL_USER"],
        password=config["MYSQL_PASSWORD"],
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with connection.cursor() as cursor:
            if args.reset:
                cursor.execute("DROP DATABASE IF EXISTS `" + database + "`")
            cursor.execute("CREATE DATABASE IF NOT EXISTS `" + database + "` "
                           "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

        connection.select_db(database)
        now = config["NOW"]().replace(microsecond=0)
        load_sql(connection, root / "db" / "schema.sql", now)
        if args.with_seed:
            load_sql(connection, root / "db" / "seed.sql", now)
    finally:
        connection.close()

    print("Database ready: " + database)


if __name__ == "__main__":
    main()
