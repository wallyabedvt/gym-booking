import os

import pytest

from app import create_app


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


def test_home_page_is_served_by_flask_test_client(app):
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"Gym Booking" in response.data


def test_health_endpoint_reports_database_without_destructive_requests(isolated_mysql_app):
    response = isolated_mysql_app.test_client().get("/healthz")

    assert response.status_code == 200
    assert response.get_json()["database"] == "ok"
