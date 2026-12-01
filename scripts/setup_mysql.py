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


def load_sql(connection, path):
    sql = Path(path).read_text(encoding="utf-8")
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    with connection.cursor() as cursor:
        for statement in statements:
            cursor.execute(statement)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-seed", action="store_true")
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
            cursor.execute("CREATE DATABASE IF NOT EXISTS `" + database + "` "
                           "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

        connection.select_db(database)
        load_sql(connection, root / "db" / "schema.sql")
        if args.with_seed:
            load_sql(connection, root / "db" / "seed.sql")
    finally:
        connection.close()

    print("Database ready: " + database)


if __name__ == "__main__":
    main()
