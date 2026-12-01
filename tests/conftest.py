import os
import re
from pathlib import Path

import pytest

from app import create_app
from app.db import get_server_connection, load_sql_file


@pytest.fixture(scope="session")
def isolated_mysql_database():
    database = os.getenv("TEST_MYSQL_DATABASE")
    if not database:
        pytest.skip("TEST_MYSQL_DATABASE is required")
    if "test" not in database.lower() or not re.fullmatch(r"[A-Za-z0-9_]+", database):
        pytest.skip("TEST_MYSQL_DATABASE must contain 'test' and use a safe identifier")
    application_database = os.getenv("MYSQL_DATABASE", "gym_booking")
    if database.lower() == application_database.lower():
        pytest.skip("TEST_MYSQL_DATABASE must be distinct from MYSQL_DATABASE")

    application = create_app(
        {"TESTING": True, "MYSQL_DATABASE": database}
    )
    connection = get_server_connection(application)
    try:
        with connection.cursor() as cursor:
            cursor.execute("DROP DATABASE IF EXISTS `" + database + "`")
            cursor.execute(
                "CREATE DATABASE `" + database + "` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        connection.close()

    root = Path(__file__).resolve().parents[1]
    load_sql_file(application, root / "db" / "schema.sql", database)
    load_sql_file(application, root / "db" / "seed.sql", database)
    yield application

    connection = get_server_connection(application)
    try:
        with connection.cursor() as cursor:
            cursor.execute("DROP DATABASE IF EXISTS `" + database + "`")
    finally:
        connection.close()
