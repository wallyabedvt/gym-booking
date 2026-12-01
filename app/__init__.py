# -*- encoding: utf-8 -*-

from flask import Flask

from app.config import get_config


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(get_config())

    if test_config:
        app.config.update(test_config)

    if app.config["TESTING"]:
        test_database = app.config["MYSQL_DATABASE"]
        application_database = get_config()["MYSQL_DATABASE"]
        if "test" not in test_database.lower():
            raise RuntimeError(
                "Testing requires an isolated MySQL database name containing 'test'"
            )
        if test_database.lower() == application_database.lower():
            raise RuntimeError(
                "Testing requires a database distinct from the application database"
            )

    from app.views import register_routes

    register_routes(app)
    return app


app = create_app()
