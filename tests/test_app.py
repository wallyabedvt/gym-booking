import os

import pytest

from app import create_app
from app.db import get_connection, get_server_connection, load_sql_file
from pathlib import Path


@pytest.fixture
def app():
    return create_app(
        {
            "TESTING": True,
            "MYSQL_DATABASE": "gym_booking_test",
        }
    )


@pytest.fixture
def isolated_mysql_app(isolated_mysql_database):
    return isolated_mysql_database


@pytest.fixture
def isolated_class_type_app(isolated_mysql_app):
    database = isolated_mysql_app.config["MYSQL_DATABASE"]
    connection = get_server_connection(isolated_mysql_app)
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
    load_sql_file(isolated_mysql_app, root / "db" / "schema.sql", database)
    load_sql_file(isolated_mysql_app, root / "db" / "seed.sql", database)
    return isolated_mysql_app


@pytest.fixture
def isolated_instructor_app(isolated_mysql_app):
    database = isolated_mysql_app.config["MYSQL_DATABASE"]
    connection = get_server_connection(isolated_mysql_app)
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
    load_sql_file(isolated_mysql_app, root / "db" / "schema.sql", database)
    load_sql_file(isolated_mysql_app, root / "db" / "seed.sql", database)
    return isolated_mysql_app


def test_home_page_is_served_by_flask_test_client(app):
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"Gym Booking" in response.data


def test_health_endpoint_reports_database_without_destructive_requests(isolated_mysql_app):
    response = isolated_mysql_app.test_client().get("/healthz")

    assert response.status_code == 200
    assert response.get_json()["database"] == "ok"


def test_staff_can_create_a_class_type(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post(
        "/class-types/create",
        data={"name": "  Pilates  ", "description": "  Reformer and mat work  "},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Pilates" in response.data
    assert b"Reformer and mat work" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, description, status FROM class_types WHERE name = %s",
                ("Pilates",),
            )
            created = cursor.fetchone()
    finally:
        connection.close()

    assert created == {
        "name": "Pilates",
        "description": "Reformer and mat work",
        "status": "active",
    }


def test_staff_can_rename_a_class_type_and_it_updates_session_display(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post(
        "/class-types/1/edit",
        data={"name": "  Gentle Yoga  ", "description": "Updated yoga description"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Gentle Yoga" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ct.name FROM class_sessions cs "
                "JOIN class_types ct ON ct.id = cs.class_type_id "
                "WHERE cs.id = (SELECT id FROM class_sessions ORDER BY id LIMIT 1)"
            )
            session_type = cursor.fetchone()
    finally:
        connection.close()

    assert session_type["name"] == "Gentle Yoga"


def test_staff_can_deactivate_a_class_type_without_removing_existing_sessions(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post("/class-types/1/deactivate", follow_redirects=True)

    assert response.status_code == 200
    assert b"inactive" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ct.status, COUNT(cs.id) AS session_count "
                "FROM class_types ct "
                "LEFT JOIN class_sessions cs ON cs.class_type_id = ct.id "
                "WHERE ct.id = 1"
            )
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["status"] == "inactive"
    assert result["session_count"] >= 1


def test_staff_can_delete_an_unreferenced_class_type(isolated_class_type_app):
    client = isolated_class_type_app.test_client()
    client.post(
        "/class-types/create",
        data={"name": "Temporary", "description": "Unused"},
    )

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM class_types WHERE name = %s",
                ("Temporary",),
            )
            temporary = cursor.fetchone()
    finally:
        connection.close()

    response = client.post(
        "/class-types/{}/delete".format(temporary["id"]),
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"deleted" in response.data


def test_duplicate_name_is_rejected_without_database_change(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            before = cursor.fetchone()["count"]
    finally:
        connection.close()

    response = client.post(
        "/class-types/create",
        data={"name": "  yOgA  ", "description": "Duplicate"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"already exists" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            after = cursor.fetchone()["count"]
    finally:
        connection.close()

    assert after == before


def test_duplicate_name_on_rename_is_rejected_without_database_change(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post(
        "/class-types/1/edit",
        data={"name": "  spin  ", "description": "Should not be saved"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"already exists" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, description FROM class_types WHERE id = 1"
            )
            unchanged = cursor.fetchone()
    finally:
        connection.close()

    assert unchanged == {
        "name": "Yoga",
        "description": "Mobility and beginner-friendly yoga practice",
    }


def test_blank_name_on_rename_is_rejected_without_database_change(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post(
        "/class-types/1/edit",
        data={"name": "   ", "description": "Should not be saved"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"name is required" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, description FROM class_types WHERE id = 1"
            )
            unchanged = cursor.fetchone()
    finally:
        connection.close()

    assert unchanged == {
        "name": "Yoga",
        "description": "Mobility and beginner-friendly yoga practice",
    }


def test_blank_name_is_rejected_without_database_change(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            before = cursor.fetchone()["count"]
    finally:
        connection.close()

    response = client.post(
        "/class-types/create",
        data={"name": "   ", "description": "Invalid"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"name is required" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            after = cursor.fetchone()["count"]
    finally:
        connection.close()

    assert after == before


def test_delete_of_referenced_class_type_is_blocked(isolated_class_type_app):
    client = isolated_class_type_app.test_client()

    response = client.post("/class-types/1/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Cannot delete" in response.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM class_types WHERE id = 1"
            )
            remaining = cursor.fetchone()["count"]
    finally:
        connection.close()

    assert remaining == 1


def test_overlong_name_is_rejected_without_database_change(isolated_class_type_app):
    client = isolated_class_type_app.test_client()
    too_long = "A" * 101

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            before = cursor.fetchone()["count"]
    finally:
        connection.close()

    create = client.post(
        "/class-types/create",
        data={"name": too_long, "description": ""},
        follow_redirects=True,
    )
    rename = client.post(
        "/class-types/1/edit",
        data={"name": too_long, "description": ""},
        follow_redirects=True,
    )

    assert create.status_code == 200
    assert rename.status_code == 200
    assert b"100 characters or fewer" in create.data
    assert b"100 characters or fewer" in rename.data

    connection = get_connection(isolated_class_type_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_types")
            after = cursor.fetchone()["count"]
            cursor.execute("SELECT name FROM class_types WHERE id = 1")
            first = cursor.fetchone()
    finally:
        connection.close()

    assert after == before
    assert first == {"name": "Yoga"}


def test_staff_can_create_an_instructor(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post(
        "/instructors/create",
        data={
            "name": "  Avery Jones  ",
            "phone": " 555-0199 ",
            "email": " avery@example.com ",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Avery Jones" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, phone, email, status FROM instructors "
                "WHERE name = %s",
                ("Avery Jones",),
            )
            created = cursor.fetchone()
    finally:
        connection.close()

    assert created == {
        "name": "Avery Jones",
        "phone": "555-0199",
        "email": "avery@example.com",
        "status": "active",
    }


def test_staff_can_edit_an_instructor(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post(
        "/instructors/1/edit",
        data={
            "name": "  Maya Chen Updated  ",
            "phone": " 555-0198 ",
            "email": " maya.updated@example.com ",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Maya Chen Updated" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, phone, email FROM instructors WHERE id = 1"
            )
            updated = cursor.fetchone()
    finally:
        connection.close()

    assert updated == {
        "name": "Maya Chen Updated",
        "phone": "555-0198",
        "email": "maya.updated@example.com",
    }


def test_malformed_instructor_email_is_rejected_without_database_change(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post(
        "/instructors/create",
        data={"name": "Test Instructor", "phone": "", "email": "not-an-email"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"valid email address" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM instructors "
                "WHERE name = %s",
                ("Test Instructor",),
            )
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["count"] == 0


def test_malformed_instructor_email_with_empty_domain_label_is_rejected(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post(
        "/instructors/create",
        data={"name": "Test Instructor", "phone": "", "email": "person@example..com"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"valid email address" in response.data


def test_staff_can_deactivate_an_instructor_without_removing_existing_sessions(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post("/instructors/1/deactivate", follow_redirects=True)

    assert response.status_code == 200
    assert b"inactive" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT i.status, COUNT(cs.id) AS session_count "
                "FROM instructors i "
                "LEFT JOIN class_sessions cs ON cs.instructor_id = i.id "
                "WHERE i.id = 1"
            )
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["status"] == "inactive"
    assert result["session_count"] >= 1


def test_staff_can_delete_an_unreferenced_instructor(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post("/instructors/3/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"deleted" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM instructors WHERE id = 3")
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["count"] == 0


def test_delete_of_referenced_instructor_is_blocked(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post("/instructors/1/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Cannot delete" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM instructors WHERE id = 1")
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["count"] == 1


def test_blank_instructor_name_is_rejected_without_database_change(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    create = client.post(
        "/instructors/create",
        data={"name": "   ", "phone": "555-0100", "email": ""},
        follow_redirects=True,
    )
    rename = client.post(
        "/instructors/1/edit",
        data={"name": "   ", "phone": "555-0100", "email": ""},
        follow_redirects=True,
    )

    assert create.status_code == 200
    assert rename.status_code == 200
    assert b"Instructor name is required" in create.data
    assert b"Instructor name is required" in rename.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM instructors WHERE id = 1")
            instructor = cursor.fetchone()
    finally:
        connection.close()

    assert instructor == {"name": "Maya Chen"}


def test_malformed_email_on_instructor_edit_is_rejected_without_database_change(isolated_instructor_app):
    client = isolated_instructor_app.test_client()

    response = client.post(
        "/instructors/1/edit",
        data={
            "name": "Maya Changed",
            "phone": "555-0100",
            "email": "not-an-email",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"valid email address" in response.data

    connection = get_connection(isolated_instructor_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, phone, email FROM instructors WHERE id = 1"
            )
            unchanged = cursor.fetchone()
    finally:
        connection.close()

    assert unchanged == {
        "name": "Maya Chen",
        "phone": "555-0101",
        "email": "maya@example.com",
    }
