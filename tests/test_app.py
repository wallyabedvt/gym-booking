from datetime import datetime
import os
from datetime import timedelta

import pytest
import pymysql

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


@pytest.fixture
def isolated_member_app(isolated_mysql_app):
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
def isolated_session_app(isolated_mysql_app):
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


def test_staff_can_create_a_member(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post(
        "/members/create",
        data={
            "name": "  Casey Patel  ",
            "phone": " 555-0199 ",
            "email": " casey@example.com ",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Casey Patel" in response.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, phone, email, status FROM members "
                "WHERE name = %s",
                ("Casey Patel",),
            )
            created = cursor.fetchone()
    finally:
        connection.close()

    assert created == {
        "name": "Casey Patel",
        "phone": "555-0199",
        "email": "casey@example.com",
        "status": "active",
    }


def test_staff_can_edit_a_member(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post(
        "/members/1/edit",
        data={
            "name": "  Alex Morgan Updated  ",
            "phone": " 555-0299 ",
            "email": " alex.updated@example.com ",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Alex Morgan Updated" in response.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, phone, email FROM members WHERE id = 1"
            )
            updated = cursor.fetchone()
    finally:
        connection.close()

    assert updated == {
        "name": "Alex Morgan Updated",
        "phone": "555-0299",
        "email": "alex.updated@example.com",
    }


def test_duplicate_member_names_and_contacts_are_allowed(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post(
        "/members/create",
        data={
            "name": "Alex Morgan",
            "phone": "555-0201",
            "email": "alex@example.com",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM members "
                "WHERE name = %s AND phone = %s AND email = %s",
                ("Alex Morgan", "555-0201", "alex@example.com"),
            )
            duplicate = cursor.fetchone()
    finally:
        connection.close()

    assert duplicate["count"] == 2


def test_malformed_member_email_is_rejected_without_database_change(isolated_member_app):
    client = isolated_member_app.test_client()

    create = client.post(
        "/members/create",
        data={"name": "Test Member", "phone": "", "email": "not-an-email"},
        follow_redirects=True,
    )
    edit = client.post(
        "/members/1/edit",
        data={"name": "Alex Changed", "phone": "", "email": "person@example..com"},
        follow_redirects=True,
    )

    assert create.status_code == 200
    assert edit.status_code == 200
    assert b"valid email address" in create.data
    assert b"valid email address" in edit.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM members WHERE name = %s",
                ("Test Member",),
            )
            created = cursor.fetchone()["count"]
            cursor.execute(
                "SELECT name, phone, email FROM members WHERE id = 1"
            )
            unchanged = cursor.fetchone()
    finally:
        connection.close()

    assert created == 0
    assert unchanged == {
        "name": "Alex Morgan",
        "phone": "555-0201",
        "email": "alex@example.com",
    }


def test_blank_and_overlong_member_names_are_rejected(isolated_member_app):
    client = isolated_member_app.test_client()

    blank_create = client.post(
        "/members/create",
        data={"name": "   ", "phone": "", "email": ""},
        follow_redirects=True,
    )
    overlong_edit = client.post(
        "/members/1/edit",
        data={"name": "A" * 151, "phone": "", "email": ""},
        follow_redirects=True,
    )

    assert b"Member name is required" in blank_create.data
    assert b"150 characters or fewer" in overlong_edit.data


def test_staff_can_deactivate_a_member_without_removing_booking_history(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post("/members/1/deactivate", follow_redirects=True)

    assert response.status_code == 200
    assert b"inactive" in response.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT m.status, COUNT(b.id) AS booking_count "
                "FROM members m "
                "LEFT JOIN bookings b ON b.member_id = m.id "
                "WHERE m.id = 1"
            )
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["status"] == "inactive"
    assert result["booking_count"] >= 1


def test_staff_can_delete_an_unreferenced_member(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post("/members/5/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"deleted" in response.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM members WHERE id = 5")
            result = cursor.fetchone()
    finally:
        connection.close()

    assert result["count"] == 0


def test_delete_of_referenced_member_is_blocked(isolated_member_app):
    client = isolated_member_app.test_client()

    response = client.post("/members/1/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Cannot delete" in response.data

    connection = get_connection(isolated_member_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM members WHERE id = 1")
            remaining = cursor.fetchone()
    finally:
        connection.close()

    assert remaining["count"] == 1


def test_staff_can_view_upcoming_sessions_with_booking_counts(isolated_session_app):
    response = isolated_session_app.test_client().get("/sessions")

    assert response.status_code == 200
    assert b"Class Schedule" in response.data
    assert b"Yoga" in response.data
    assert b"Maya Chen" in response.data
    assert b"Capacity" in response.data
    assert b"Active bookings" in response.data
    assert b"Edit" in response.data
    assert b"Cancel" in response.data
    assert b"Delete" in response.data


def test_schedule_uses_the_app_clock_to_decide_upcoming_sessions(
    isolated_session_app, monkeypatch
):
    client = isolated_session_app.test_client()

    monkeypatch.setitem(isolated_session_app.config, "NOW", lambda: datetime(2000, 1, 1))
    past_now = client.get("/sessions")
    monkeypatch.setitem(isolated_session_app.config, "NOW", lambda: datetime(2100, 1, 1))
    future_now = client.get("/sessions")

    assert past_now.status_code == 200
    assert future_now.status_code == 200
    assert b"View roster" in past_now.data
    assert b"View roster" not in future_now.data


def test_staff_can_view_active_and_canceled_roster_history(isolated_session_app):
    client = isolated_session_app.test_client()
    active_response = client.get("/sessions/1/roster")
    canceled_response = client.get("/sessions/2/roster")

    assert active_response.status_code == 200
    assert b"Session Roster" in active_response.data
    assert b"Alex Morgan" in active_response.data
    assert b"Taylor Kim" in active_response.data
    assert b"active" in active_response.data
    assert b"over-capacity" in active_response.data
    assert canceled_response.status_code == 200
    assert b"Taylor Kim" in canceled_response.data
    assert b"canceled" in canceled_response.data
    assert b"booking" in canceled_response.data


def test_staff_can_create_an_ordinary_booking_for_an_active_member(
    isolated_session_app,
):
    client = isolated_session_app.test_client()

    response = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Booking created." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT member_id, session_id, status, is_confirmed_extra "
                "FROM bookings WHERE session_id = 2 AND member_id = 1"
            )
            booking = cursor.fetchone()
    finally:
        connection.close()

    assert booking == {
        "member_id": 1,
        "session_id": 2,
        "status": "active",
        "is_confirmed_extra": 0,
    }


def test_duplicate_active_booking_is_rejected_but_database_still_allows_history(
    isolated_session_app,
):
    client = isolated_session_app.test_client()

    first = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )
    second = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )

    assert b"Booking created." in first.data
    assert b"already has an active booking" in second.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM bookings "
                "WHERE member_id = 1 AND session_id = 2 AND status = 'active'"
            )
            active_count = cursor.fetchone()["count"]
            cursor.execute(
                "UPDATE bookings SET status = 'canceled', canceled_at = NOW(), "
                "cancellation_source = 'booking' "
                "WHERE member_id = 1 AND session_id = 2 AND status = 'active'"
            )
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
    finally:
        connection.close()

    assert active_count == 1


def test_duplicate_active_booking_is_enforced_by_the_database(
    isolated_session_app,
):
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
            with pytest.raises(pymysql.IntegrityError):
                cursor.execute(
                    "INSERT INTO bookings "
                    "(member_id, session_id, status, is_confirmed_extra) "
                    "VALUES (1, 2, 'active', FALSE)"
                )
    finally:
        connection.close()


def test_inactive_member_and_full_capacity_reject_ordinary_bookings(
    isolated_session_app,
):
    client = isolated_session_app.test_client()

    inactive = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "5"},
        follow_redirects=True,
    )
    assert b"Inactive members cannot receive new bookings" in inactive.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE class_sessions SET capacity = 1 WHERE id = 2"
            )
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
    finally:
        connection.close()

    full = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "2"},
        follow_redirects=True,
    )
    assert b"This session has reached capacity" in full.data


def test_staff_must_confirm_first_over_capacity_booking_and_second_is_rejected(
    isolated_session_app,
):
    client = isolated_session_app.test_client()
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE class_sessions SET capacity = 1 WHERE id = 2")
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
    finally:
        connection.close()

    ordinary = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "2"},
        follow_redirects=True,
    )
    assert b"reached capacity" in ordinary.data
    assert b"Confirm over-capacity booking" in ordinary.data

    confirmed = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "2", "confirm_extra": "1"},
        follow_redirects=True,
    )
    assert b"Over-capacity booking confirmed." in confirmed.data

    ordinary_after_extra = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "4"},
        follow_redirects=True,
    )
    assert b"reached capacity" in ordinary_after_extra.data

    second = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "3", "confirm_extra": "1"},
        follow_redirects=True,
    )
    assert b"only one" in second.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS extra_count "
                "FROM bookings "
                "WHERE session_id = 2 AND status = 'active' "
                "AND is_confirmed_extra = TRUE"
            )
            extra_count = cursor.fetchone()["extra_count"]
    finally:
        connection.close()

    assert extra_count == 1


def test_canceling_override_allows_another_confirmed_rebooking(
    isolated_session_app,
):
    client = isolated_session_app.test_client()
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE class_sessions SET capacity = 1 WHERE id = 2")
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
    finally:
        connection.close()

    confirmed = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "2", "confirm_extra": "1"},
        follow_redirects=True,
    )
    assert b"Over-capacity booking confirmed." in confirmed.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM bookings "
                "WHERE session_id = 2 AND member_id = 2 "
                "AND status = 'active' AND is_confirmed_extra = TRUE"
            )
            override_id = cursor.fetchone()["id"]
    finally:
        connection.close()

    canceled = client.post(
        "/bookings/{}/cancel".format(override_id),
        follow_redirects=True,
    )
    assert b"Booking canceled." in canceled.data

    rebooked = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "3", "confirm_extra": "1"},
        follow_redirects=True,
    )
    assert b"Over-capacity booking confirmed." in rebooked.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT status, is_confirmed_extra, cancellation_source "
                "FROM bookings "
                "WHERE session_id = 2 AND member_id = 2"
            )
            canceled_override = cursor.fetchone()
            cursor.execute(
                "SELECT COUNT(*) AS extra_count "
                "FROM bookings "
                "WHERE session_id = 2 AND status = 'active' "
                "AND is_confirmed_extra = TRUE"
            )
            extra_count = cursor.fetchone()["extra_count"]
    finally:
        connection.close()

    assert canceled_override["status"] == "canceled"
    assert canceled_override["is_confirmed_extra"] == 1
    assert canceled_override["cancellation_source"] == "booking"
    assert extra_count == 1


def test_canceling_booking_frees_spot_and_allows_rebooking(
    isolated_session_app,
):
    client = isolated_session_app.test_client()
    client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM bookings "
                "WHERE member_id = 1 AND session_id = 2 AND status = 'active'"
            )
            booking_id = cursor.fetchone()["id"]
    finally:
        connection.close()

    canceled = client.post(
        "/bookings/{}/cancel".format(booking_id),
        follow_redirects=True,
    )
    assert b"Booking canceled." in canceled.data

    rebooked = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )
    assert b"Booking created." in rebooked.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT status, cancellation_source, canceled_at "
                "FROM bookings "
                "WHERE member_id = 1 AND session_id = 2 "
                "ORDER BY id"
            )
            history = cursor.fetchall()
    finally:
        connection.close()

    assert history[0]["status"] == "canceled"
    assert history[0]["cancellation_source"] == "booking"
    assert history[0]["canceled_at"] is not None
    assert history[1]["status"] == "active"


def test_booking_and_cancellation_boundaries_use_the_app_clock(
    isolated_session_app, monkeypatch
):
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE class_sessions SET start_at = %s, end_at = %s "
                "WHERE id = 2",
                (datetime(2030, 1, 10, 10, 0), datetime(2030, 1, 10, 11, 0)),
            )
    finally:
        connection.close()

    client = isolated_session_app.test_client()
    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 10, 9, 59, 59),
    )
    just_before_booking = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )
    assert b"Booking created." in just_before_booking.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM bookings "
                "WHERE member_id = 1 AND session_id = 2 AND status = 'active'"
            )
            before_booking_id = cursor.fetchone()["id"]
    finally:
        connection.close()

    just_before_cancellation = client.post(
        "/bookings/{}/cancel".format(before_booking_id),
        follow_redirects=True,
    )
    assert b"Booking canceled." in just_before_cancellation.data

    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 10, 10, 0),
    )

    booking = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "1"},
        follow_redirects=True,
    )
    assert b"Booking is prohibited at or after" in booking.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO bookings "
                "(member_id, session_id, status, is_confirmed_extra) "
                "VALUES (1, 2, 'active', FALSE)"
            )
            cursor.execute(
                "SELECT id FROM bookings "
                "WHERE member_id = 1 AND session_id = 2 AND status = 'active'"
            )
            booking_id = cursor.fetchone()["id"]
    finally:
        connection.close()

    cancellation = client.post(
        "/bookings/{}/cancel".format(booking_id),
        follow_redirects=True,
    )
    assert b"Canceling is prohibited at or after" in cancellation.data

    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 10, 10, 0, 1),
    )
    after_booking = client.post(
        "/sessions/2/bookings/create",
        data={"member_id": "2"},
        follow_redirects=True,
    )
    assert b"Booking is prohibited at or after" in after_booking.data
    after_cancellation = client.post(
        "/bookings/{}/cancel".format(booking_id),
        follow_redirects=True,
    )
    assert b"Canceling is prohibited at or after" in after_cancellation.data


def test_staff_can_create_a_session_with_active_type_and_instructor(isolated_session_app):
    client = isolated_session_app.test_client()

    response = client.post(
        "/sessions/create",
        data={
            "class_type_id": "2",
            "instructor_id": "2",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "12",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Session created." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ct.name AS class_type_name, i.name AS instructor_name, "
                "cs.start_at, cs.end_at, cs.capacity "
                "FROM class_sessions cs "
                "JOIN class_types ct ON ct.id = cs.class_type_id "
                "JOIN instructors i ON i.id = cs.instructor_id "
                "WHERE cs.capacity = 12"
            )
            created = cursor.fetchone()
    finally:
        connection.close()

    assert created["class_type_name"] == "Spin"
    assert created["instructor_name"] == "Jordan Blake"
    assert created["capacity"] == 12


def test_invalid_session_times_are_rejected_without_database_change(isolated_session_app):
    client = isolated_session_app.test_client()
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_sessions")
            before = cursor.fetchone()["count"]
    finally:
        connection.close()

    cases = [
        (
            {"start_at": "2030-01-10T12:00", "end_at": "2030-01-10T11:00"},
            b"End time must be after start time",
        ),
        (
            {"start_at": "2030-01-10T12:00", "end_at": "2030-01-10T12:00"},
            b"End time must be after start time",
        ),
        (
            {"start_at": "", "end_at": "2030-01-10T12:00"},
            b"Start and end times are required",
        ),
        (
            {"start_at": "not-a-time", "end_at": "2030-01-10T12:00"},
            b"Enter valid start and end times",
        ),
        (
            {"start_at": "2030-01-10", "end_at": "2030-01-10T12:00"},
            b"Enter valid start and end times",
        ),
    ]

    for times, expected in cases:
        data = {
            "class_type_id": "1",
            "instructor_id": "1",
            "capacity": "10",
            **times,
        }
        response = client.post("/sessions/create", data=data, follow_redirects=True)
        assert expected in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_sessions")
            after = cursor.fetchone()["count"]
    finally:
        connection.close()

    assert after == before


def test_invalid_session_capacity_is_rejected_without_database_change(isolated_session_app):
    client = isolated_session_app.test_client()
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_sessions")
            before = cursor.fetchone()["count"]
    finally:
        connection.close()

    for capacity in ("", "0", "-1", "abc", "65536"):
        response = client.post(
            "/sessions/create",
            data={
                "class_type_id": "1",
                "instructor_id": "1",
                "start_at": "2030-01-10T10:00",
                "end_at": "2030-01-10T11:00",
                "capacity": capacity,
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Capacity" in response.data
        assert b"Session created." not in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS count FROM class_sessions")
            after = cursor.fetchone()["count"]
    finally:
        connection.close()

    assert after == before


def test_instructor_overlaps_are_rejected_but_back_to_back_is_allowed(isolated_session_app):
    client = isolated_session_app.test_client()

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT start_at, end_at FROM class_sessions "
                "WHERE instructor_id = 1 ORDER BY start_at LIMIT 1"
            )
            existing = cursor.fetchone()
    finally:
        connection.close()

    overlap_start = existing["start_at"] + timedelta(minutes=15)
    overlap_end = existing["end_at"] - timedelta(minutes=15)
    overlap = client.post(
        "/sessions/create",
        data={
            "class_type_id": "2",
            "instructor_id": "1",
            "start_at": overlap_start.strftime("%Y-%m-%dT%H:%M:%S"),
            "end_at": overlap_end.strftime("%Y-%m-%dT%H:%M:%S"),
            "capacity": "10",
        },
        follow_redirects=True,
    )
    assert overlap.status_code == 200
    assert b"overlaps another class session" in overlap.data

    back_to_back_start = existing["end_at"]
    back_to_back_end = existing["end_at"] + timedelta(minutes=30)

    allowed = client.post(
        "/sessions/create",
        data={
            "class_type_id": "2",
            "instructor_id": "1",
            "start_at": back_to_back_start.strftime("%Y-%m-%dT%H:%M:%S"),
            "end_at": back_to_back_end.strftime("%Y-%m-%dT%H:%M:%S"),
            "capacity": "10",
        },
        follow_redirects=True,
    )
    assert b"Session created." in allowed.data, allowed.data.decode("utf-8", errors="replace")


def test_staff_can_cancel_a_session_and_cancel_active_booking_history(
    isolated_session_app, monkeypatch
):
    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 1),
    )
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE class_sessions SET start_at = %s, end_at = %s "
                "WHERE id = 1",
                (datetime(2030, 1, 10, 10, 0), datetime(2030, 1, 10, 11, 0)),
            )
    finally:
        connection.close()

    client = isolated_session_app.test_client()

    response = client.post("/sessions/1/cancel", follow_redirects=True)

    assert response.status_code == 200
    assert b"Session canceled." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT status, canceled_at FROM class_sessions WHERE id = 1"
            )
            session = cursor.fetchone()
            cursor.execute(
                "SELECT status, cancellation_source, COUNT(*) AS count "
                "FROM bookings WHERE session_id = 1 "
                "GROUP BY status, cancellation_source"
            )
            booking_history = cursor.fetchall()
    finally:
        connection.close()

    assert session["status"] == "canceled"
    assert session["canceled_at"] is not None
    assert booking_history == [
        {
            "status": "canceled",
            "cancellation_source": "session",
            "count": 4,
        }
    ]


def test_staff_can_delete_a_session_with_no_booking_history(isolated_session_app):
    client = isolated_session_app.test_client()

    response = client.post(
        "/sessions/create",
        data={
            "class_type_id": "2",
            "instructor_id": "2",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "12",
        },
        follow_redirects=True,
    )
    assert b"Session created." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM class_sessions WHERE capacity = 12 "
                "ORDER BY id DESC LIMIT 1"
            )
            created = cursor.fetchone()
    finally:
        connection.close()

    response = client.post(
        "/sessions/{}/delete".format(created["id"]),
        follow_redirects=True,
    )
    assert b"Session deleted." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS count FROM class_sessions WHERE id = %s",
                (created["id"],),
            )
            remaining = cursor.fetchone()
    finally:
        connection.close()

    assert remaining["count"] == 0


def test_staff_cannot_delete_a_session_with_booking_history(isolated_session_app):
    response = isolated_session_app.test_client().post(
        "/sessions/1/delete",
        follow_redirects=True,
    )

    assert b"cannot be permanently deleted" in response.data


def test_edit_rejects_capacity_below_active_booking_count(isolated_session_app):
    response = isolated_session_app.test_client().post(
        "/sessions/1/edit",
        data={
            "class_type_id": "1",
            "instructor_id": "1",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "2",
        },
        follow_redirects=True,
    )

    assert b"Capacity cannot be lower than the active booking count" in response.data


def test_edit_and_cancel_boundaries_use_the_app_clock(
    isolated_session_app, monkeypatch
):
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE class_sessions SET start_at = %s, end_at = %s "
                "WHERE id = 1",
                (datetime(2030, 1, 10, 10, 0), datetime(2030, 1, 10, 11, 0)),
            )
    finally:
        connection.close()

    client = isolated_session_app.test_client()

    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 9, 23, 59, 59),
    )
    just_before_edit = client.post(
        "/sessions/1/edit",
        data={
            "class_type_id": "1",
            "instructor_id": "1",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "4",
        },
        follow_redirects=True,
    )
    assert b"Session updated." in just_before_edit.data

    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 10, 10, 0, 0),
    )
    exactly_at = client.post("/sessions/1/cancel", follow_redirects=True)
    assert b"prohibited at or after" in exactly_at.data

    monkeypatch.setitem(
        isolated_session_app.config,
        "NOW",
        lambda: datetime(2030, 1, 10, 10, 0, 1),
    )
    after_start = client.post("/sessions/1/edit", data={
        "class_type_id": "1",
        "instructor_id": "1",
        "start_at": "2030-01-10T12:00",
        "end_at": "2030-01-10T13:00",
        "capacity": "4",
    }, follow_redirects=True)
    assert b"prohibited at or after" in after_start.data


def test_staff_can_edit_a_session_before_it_starts(isolated_session_app):
    client = isolated_session_app.test_client()

    response = client.post(
        "/sessions/1/edit",
        data={
            "class_type_id": "2",
            "instructor_id": "2",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "12",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Session updated." in response.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT ct.name AS class_type_name, i.name AS instructor_name, "
                "cs.start_at, cs.end_at, cs.capacity "
                "FROM class_sessions cs "
                "JOIN class_types ct ON ct.id = cs.class_type_id "
                "JOIN instructors i ON i.id = cs.instructor_id "
                "WHERE cs.id = 1"
            )
            updated = cursor.fetchone()
    finally:
        connection.close()

    assert updated["class_type_name"] == "Spin"
    assert updated["instructor_name"] == "Jordan Blake"
    assert updated["capacity"] == 12


def test_session_with_confirmed_extra_booking_can_be_edited_at_capacity_minus_one(
    isolated_session_app,
):
    # Seeded Yoga session 1: capacity 3, four active bookings (one staff-confirmed extra).
    client = isolated_session_app.test_client()
    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT start_at, end_at FROM class_sessions WHERE id = 1")
            original = cursor.fetchone()
    finally:
        connection.close()
    start_value = original["start_at"].strftime("%Y-%m-%dT%H:%M")
    new_end = original["end_at"] + timedelta(minutes=15)
    end_value = new_end.strftime("%Y-%m-%dT%H:%M")

    kept = client.post(
        "/sessions/1/edit",
        data={
            "class_type_id": "1",
            "instructor_id": "1",
            "start_at": start_value,
            "end_at": end_value,
            "capacity": "3",
        },
        follow_redirects=True,
    )
    too_low = client.post(
        "/sessions/1/edit",
        data={
            "class_type_id": "1",
            "instructor_id": "1",
            "start_at": start_value,
            "end_at": end_value,
            "capacity": "2",
        },
        follow_redirects=True,
    )

    assert b"Session updated." in kept.data
    assert b"Capacity cannot be lower" in too_low.data

    connection = get_connection(isolated_session_app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT end_at, capacity FROM class_sessions WHERE id = 1")
            updated = cursor.fetchone()
    finally:
        connection.close()

    assert updated["capacity"] == 3
    assert updated["end_at"].strftime("%Y-%m-%dT%H:%M") == end_value


def test_inactive_types_and_instructors_are_unavailable_but_existing_sessions_remain(isolated_session_app):
    client = isolated_session_app.test_client()

    client.post("/class-types/1/deactivate", follow_redirects=True)
    client.post("/instructors/1/deactivate", follow_redirects=True)

    schedule = client.get("/sessions")
    assert schedule.status_code == 200
    assert b"Yoga" in schedule.data
    assert b"Maya Chen" in schedule.data
    assert b"Sam Rivera" not in schedule.data

    rejected_type = client.post(
        "/sessions/create",
        data={
            "class_type_id": "1",
            "instructor_id": "2",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "10",
        },
        follow_redirects=True,
    )
    assert b"Select an active class type." in rejected_type.data

    rejected_instructor = client.post(
        "/sessions/create",
        data={
            "class_type_id": "2",
            "instructor_id": "1",
            "start_at": "2030-01-10T10:00",
            "end_at": "2030-01-10T11:00",
            "capacity": "10",
        },
        follow_redirects=True,
    )
    assert b"Select an active instructor." in rejected_instructor.data
