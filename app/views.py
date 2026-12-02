# -*- encoding: utf-8 -*-

import pymysql
import re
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


INSTRUCTOR_NAME_MAX_LENGTH = 150
INSTRUCTOR_PHONE_MAX_LENGTH = 50
INSTRUCTOR_EMAIL_MAX_LENGTH = 254


def trimmed_optional(value):
    return (value or "").strip() or None


def instructor_name_error(name):
    if not name:
        return "Instructor name is required."
    if len(name) > INSTRUCTOR_NAME_MAX_LENGTH:
        return f"Instructor name must be {INSTRUCTOR_NAME_MAX_LENGTH} characters or fewer."
    return None


def phone_error(phone):
    if phone and len(phone) > INSTRUCTOR_PHONE_MAX_LENGTH:
        return f"Phone must be {INSTRUCTOR_PHONE_MAX_LENGTH} characters or fewer."
    return None


def email_error(email):
    if email and len(email) > INSTRUCTOR_EMAIL_MAX_LENGTH:
        return f"Email must be {INSTRUCTOR_EMAIL_MAX_LENGTH} characters or fewer."
    if email:
        if email.count("@") != 1:
            return "Enter a valid email address."
        local, domain = email.split("@")
        if (
            not local
            or len(local) > 64
            or local.startswith(".")
            or local.endswith(".")
            or ".." in local
            or re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+", local) is None
        ):
            return "Enter a valid email address."
        domain_labels = domain.split(".")
        if (
            len(domain_labels) < 2
            or any(
                not label
                or len(label) > 63
                or label.startswith("-")
                or label.endswith("-")
                or re.fullmatch(r"[A-Za-z0-9-]+", label) is None
                for label in domain_labels
            )
        ):
            return "Enter a valid email address."
    return None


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


def find_instructor(connection, instructor_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, phone, email, status FROM instructors WHERE id = %s",
            (instructor_id,),
        )
        return cursor.fetchone()


def find_member(connection, member_id):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, phone, email, status FROM members WHERE id = %s",
            (member_id,),
        )
        return cursor.fetchone()


MEMBER_NAME_MAX_LENGTH = 150


def member_name_error(name):
    if not name:
        return "Member name is required."
    if len(name) > MEMBER_NAME_MAX_LENGTH:
        return f"Member name must be {MEMBER_NAME_MAX_LENGTH} characters or fewer."
    return None


def register_routes(app):
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/healthz")
    def healthz():
        healthcheck(app)
        return jsonify({"database": "ok"})

    @app.route("/instructors")
    def instructors():
        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, phone, email, status, updated_at "
                    "FROM instructors ORDER BY name"
                )
                instructors = cursor.fetchall()
        finally:
            connection.close()
        return render_template("instructors/index.html", instructors=instructors)

    @app.route("/instructors/create", methods=["POST"])
    def create_instructor():
        name = trimmed_name(request.form.get("name"))
        phone = trimmed_optional(request.form.get("phone"))
        email = trimmed_optional(request.form.get("email"))

        error = instructor_name_error(name)
        if error is None:
            error = phone_error(phone)
        if error is None:
            error = email_error(email)
        if error:
            flash(error, "danger")
            return redirect(url_for("instructors"))

        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO instructors (name, phone, email, status) "
                    "VALUES (%s, %s, %s, 'active')",
                    (name, phone, email),
                )
        finally:
            connection.close()

        flash("Instructor created.", "success")
        return redirect(url_for("instructors"))

    @app.route("/instructors/<int:instructor_id>/edit", methods=["POST"])
    def edit_instructor(instructor_id):
        name = trimmed_name(request.form.get("name"))
        phone = trimmed_optional(request.form.get("phone"))
        email = trimmed_optional(request.form.get("email"))

        error = instructor_name_error(name)
        if error is None:
            error = phone_error(phone)
        if error is None:
            error = email_error(email)
        if error:
            flash(error, "danger")
            return redirect(url_for("instructors"))

        connection = get_connection(app)
        try:
            if find_instructor(connection, instructor_id) is None:
                flash("Instructor not found.", "danger")
                return redirect(url_for("instructors"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE instructors SET name = %s, phone = %s, email = %s "
                    "WHERE id = %s",
                    (name, phone, email, instructor_id),
                )
        finally:
            connection.close()

        flash("Instructor updated.", "success")
        return redirect(url_for("instructors"))

    @app.route("/instructors/<int:instructor_id>/deactivate", methods=["POST"])
    def deactivate_instructor(instructor_id):
        connection = get_connection(app)
        try:
            if find_instructor(connection, instructor_id) is None:
                flash("Instructor not found.", "danger")
                return redirect(url_for("instructors"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE instructors SET status = 'inactive' WHERE id = %s",
                    (instructor_id,),
                )
        finally:
            connection.close()

        flash("Instructor deactivated.", "success")
        return redirect(url_for("instructors"))

    @app.route("/instructors/<int:instructor_id>/delete", methods=["POST"])
    def delete_instructor(instructor_id):
        connection = get_connection(app)
        try:
            if find_instructor(connection, instructor_id) is None:
                flash("Instructor not found.", "danger")
                return redirect(url_for("instructors"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM class_sessions "
                    "WHERE instructor_id = %s LIMIT 1",
                    (instructor_id,),
                )
                referenced = cursor.fetchone()
            if referenced:
                flash(
                    "Cannot delete this instructor because a session references it.",
                    "danger",
                )
                return redirect(url_for("instructors"))
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM instructors WHERE id = %s",
                        (instructor_id,),
                    )
            except pymysql.err.IntegrityError:
                flash(
                    "Cannot delete this instructor because a session references it.",
                    "danger",
                )
                return redirect(url_for("instructors"))
        finally:
            connection.close()

        flash("Instructor deleted.", "success")
        return redirect(url_for("instructors"))

    @app.route("/members")
    def members():
        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, phone, email, status, updated_at "
                    "FROM members ORDER BY name"
                )
                members = cursor.fetchall()
        finally:
            connection.close()
        return render_template("members/index.html", members=members)

    @app.route("/members/create", methods=["POST"])
    def create_member():
        name = trimmed_name(request.form.get("name"))
        phone = trimmed_optional(request.form.get("phone"))
        email = trimmed_optional(request.form.get("email"))

        error = member_name_error(name)
        if error is None:
            error = phone_error(phone)
        if error is None:
            error = email_error(email)
        if error:
            flash(error, "danger")
            return redirect(url_for("members"))

        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO members (name, phone, email, status) "
                    "VALUES (%s, %s, %s, 'active')",
                    (name, phone, email),
                )
        finally:
            connection.close()

        flash("Member created.", "success")
        return redirect(url_for("members"))

    @app.route("/members/<int:member_id>/edit", methods=["POST"])
    def edit_member(member_id):
        name = trimmed_name(request.form.get("name"))
        phone = trimmed_optional(request.form.get("phone"))
        email = trimmed_optional(request.form.get("email"))

        error = member_name_error(name)
        if error is None:
            error = phone_error(phone)
        if error is None:
            error = email_error(email)
        if error:
            flash(error, "danger")
            return redirect(url_for("members"))

        connection = get_connection(app)
        try:
            if find_member(connection, member_id) is None:
                flash("Member not found.", "danger")
                return redirect(url_for("members"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE members SET name = %s, phone = %s, email = %s "
                    "WHERE id = %s",
                    (name, phone, email, member_id),
                )
        finally:
            connection.close()

        flash("Member updated.", "success")
        return redirect(url_for("members"))

    @app.route("/members/<int:member_id>/deactivate", methods=["POST"])
    def deactivate_member(member_id):
        connection = get_connection(app)
        try:
            if find_member(connection, member_id) is None:
                flash("Member not found.", "danger")
                return redirect(url_for("members"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE members SET status = 'inactive' WHERE id = %s",
                    (member_id,),
                )
        finally:
            connection.close()

        flash("Member deactivated.", "success")
        return redirect(url_for("members"))

    @app.route("/members/<int:member_id>/delete", methods=["POST"])
    def delete_member(member_id):
        connection = get_connection(app)
        try:
            if find_member(connection, member_id) is None:
                flash("Member not found.", "danger")
                return redirect(url_for("members"))
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM bookings WHERE member_id = %s LIMIT 1",
                    (member_id,),
                )
                referenced = cursor.fetchone()
            if referenced:
                flash(
                    "Cannot delete this member because a booking references it.",
                    "danger",
                )
                return redirect(url_for("members"))
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM members WHERE id = %s",
                        (member_id,),
                    )
            except pymysql.err.IntegrityError:
                flash(
                    "Cannot delete this member because a booking references it.",
                    "danger",
                )
                return redirect(url_for("members"))
        finally:
            connection.close()

        flash("Member deleted.", "success")
        return redirect(url_for("members"))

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
