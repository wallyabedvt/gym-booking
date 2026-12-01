# -*- encoding: utf-8 -*-

import pymysql
from flask import jsonify, render_template, request, redirect, url_for, flash

from app.db import healthcheck, get_connection


def trimmed_name(value):
    return (value or "").strip()


CLASS_TYPE_NAME_MAX_LENGTH = 100  # matches class_types.name VARCHAR(100)


def class_type_name_error(name):
    if not name:
        return "Class type name is required."
    if len(name) > CLASS_TYPE_NAME_MAX_LENGTH:
        return f"Class type name must be {CLASS_TYPE_NAME_MAX_LENGTH} characters or fewer."
    return None


def trimmed_description(value):
    return (value or "").strip() or None


def find_class_type(connection, class_type_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, description, status FROM class_types WHERE id = %s",
            (class_type_id,),
        )
        return cursor.fetchone()


def class_type_name_exists(connection, name, excluding_id=None):
    if excluding_id is None:
        sql = "SELECT id FROM class_types WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))"
        params = (name,)
    else:
        sql = (
            "SELECT id FROM class_types "
            "WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s)) AND id <> %s"
        )
        params = (name, excluding_id)
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone() is not None


def register_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/healthz")
    def healthz():
        healthcheck(app)
        return jsonify({"database": "ok"})

    @app.route("/class-types")
    def class_types():
        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, description, status, updated_at "
                    "FROM class_types ORDER BY name"
                )
                class_types = cursor.fetchall()
        finally:
            connection.close()
        return render_template("class_types/index.html", class_types=class_types)

    @app.route("/class-types/create", methods=["POST"])
    def create_class_type():
        name = trimmed_name(request.form.get("name"))
        description = trimmed_description(request.form.get("description"))
        error = class_type_name_error(name)
        if error:
            flash(error, "danger")
            return redirect(url_for("class_types"))

        connection = get_connection(app)
        try:
            if class_type_name_exists(connection, name):
                flash("A class type with that name already exists.", "danger")
                return redirect(url_for("class_types"))
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO class_types (name, description, status) "
                        "VALUES (%s, %s, 'active')",
                        (name, description),
                    )
            except pymysql.err.IntegrityError:
                flash("A class type with that name already exists.", "danger")
                return redirect(url_for("class_types"))
        finally:
            connection.close()

        flash("Class type created.", "success")
        return redirect(url_for("class_types"))

    @app.route("/class-types/<int:class_type_id>/edit", methods=["POST"])
    def edit_class_type(class_type_id):
        name = trimmed_name(request.form.get("name"))
        description = trimmed_description(request.form.get("description"))
        error = class_type_name_error(name)
        if error:
            flash(error, "danger")
            return redirect(url_for("class_types"))

        connection = get_connection(app)
        try:
            if find_class_type(connection, class_type_id) is None:
                flash("Class type not found.", "danger")
                return redirect(url_for("class_types"))
            if class_type_name_exists(connection, name, excluding_id=class_type_id):
                flash("A class type with that name already exists.", "danger")
                return redirect(url_for("class_types"))
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE class_types SET name = %s, description = %s "
                        "WHERE id = %s",
                        (name, description, class_type_id),
                    )
            except pymysql.err.IntegrityError:
                flash("A class type with that name already exists.", "danger")
                return redirect(url_for("class_types"))
        finally:
            connection.close()

        flash("Class type renamed.", "success")
        return redirect(url_for("class_types"))

    @app.route("/class-types/<int:class_type_id>/deactivate", methods=["POST"])
    def deactivate_class_type(class_type_id):
        connection = get_connection(app)
        try:
            if find_class_type(connection, class_type_id) is None:
                flash("Class type not found.", "danger")
                return redirect(url_for("class_types"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE class_types SET status = 'inactive' WHERE id = %s",
                    (class_type_id,),
                )
        finally:
            connection.close()

        flash("Class type deactivated.", "success")
        return redirect(url_for("class_types"))

    @app.route("/class-types/<int:class_type_id>/delete", methods=["POST"])
    def delete_class_type(class_type_id):
        connection = get_connection(app)
        try:
            if find_class_type(connection, class_type_id) is None:
                flash("Class type not found.", "danger")
                return redirect(url_for("class_types"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM class_sessions WHERE class_type_id = %s LIMIT 1",
                    (class_type_id,),
                )
                referenced = cursor.fetchone()
            if referenced:
                flash(
                    "Cannot delete this class type because a session references it.",
                    "danger",
                )
                return redirect(url_for("class_types"))
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM class_types WHERE id = %s",
                        (class_type_id,),
                    )
            except pymysql.err.IntegrityError:
                flash(
                    "Cannot delete this class type because a session references it.",
                    "danger",
                )
                return redirect(url_for("class_types"))
        finally:
            connection.close()

        flash("Class type deleted.", "success")
        return redirect(url_for("class_types"))
