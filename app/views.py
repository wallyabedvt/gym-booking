# -*- encoding: utf-8 -*-

from flask import jsonify, render_template

from app.db import healthcheck


def register_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/healthz")
    def healthz():
        healthcheck(app)
        return jsonify({"database": "ok"})
