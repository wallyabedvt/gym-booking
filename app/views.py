# -*- encoding: utf-8 -*-

import pymysql
import re
from datetime import datetime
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

    @app.route("/sessions")
    def sessions():
        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT cs.id, ct.name AS class_type_name, "
                    "i.name AS instructor_name, cs.start_at, cs.end_at, "
                    "cs.capacity, cs.status, cs.canceled_at, "
                    "COUNT(CASE WHEN b.status = 'active' "
                    "THEN 1 ELSE NULL END) AS active_booking_count "
                    "FROM class_sessions cs "
                    "JOIN class_types ct ON ct.id = cs.class_type_id "
                    "JOIN instructors i ON i.id = cs.instructor_id "
                    "LEFT JOIN bookings b ON b.session_id = cs.id "
                    "WHERE (cs.status = 'scheduled' AND cs.start_at >= %s) "
                    "OR cs.status = 'canceled' "
                    "GROUP BY cs.id, ct.name, i.name, cs.start_at, cs.end_at, "
                    "cs.capacity, cs.status, cs.canceled_at "
                    "ORDER BY cs.start_at",
                    # Use the app's replaceable clock, not MySQL NOW(), so tests can set "now".
                    (app.config["NOW"](),),
                )
                sessions = cursor.fetchall()

                cursor.execute(
                    "SELECT id, name FROM class_types "
                    "WHERE status = 'active' ORDER BY name"
                )
                active_class_types = cursor.fetchall()

                cursor.execute(
                    "SELECT id, name FROM instructors "
                    "WHERE status = 'active' ORDER BY name"
                )
                active_instructors = cursor.fetchall()
        finally:
            connection.close()
        return render_template(
            "sessions/index.html",
            sessions=sessions,
            active_class_types=active_class_types,
            active_instructors=active_instructors,
        )

    @app.route("/sessions/create", methods=["POST"])
    def create_session():
        class_type_id = request.form.get("class_type_id")
        instructor_id = request.form.get("instructor_id")
        start_value = (request.form.get("start_at") or "").strip()
        end_value = (request.form.get("end_at") or "").strip()
        capacity_value = (request.form.get("capacity") or "").strip()

        if not class_type_id:
            flash("Select a class type.", "danger")
            return redirect(url_for("sessions"))
        if not instructor_id:
            flash("Select an instructor.", "danger")
            return redirect(url_for("sessions"))
        if not start_value or not end_value:
            flash("Start and end times are required.", "danger")
            return redirect(url_for("sessions"))

        local_datetime_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?$"
        if re.fullmatch(local_datetime_pattern, start_value) is None or re.fullmatch(
            local_datetime_pattern, end_value
        ) is None:
            flash("Enter valid start and end times.", "danger")
            return redirect(url_for("sessions"))

        try:
            start_at = datetime.fromisoformat(start_value)
            end_at = datetime.fromisoformat(end_value)
        except ValueError:
            flash("Enter valid start and end times.", "danger")
            return redirect(url_for("sessions"))

        if end_at <= start_at:
            flash("End time must be after start time.", "danger")
            return redirect(url_for("sessions"))

        try:
            capacity = int(capacity_value)
        except (TypeError, ValueError):
            flash("Capacity must be at least 1.", "danger")
            return redirect(url_for("sessions"))
        if capacity < 1:
            flash("Capacity must be at least 1.", "danger")
            return redirect(url_for("sessions"))
        if capacity > 65535:
            flash("Capacity must be 65535 or fewer.", "danger")
            return redirect(url_for("sessions"))

        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM class_types "
                    "WHERE id = %s AND status = 'active'",
                    (class_type_id,),
                )
                class_type = cursor.fetchone()
                cursor.execute(
                    "SELECT id FROM instructors "
                    "WHERE id = %s AND status = 'active'",
                    (instructor_id,),
                )
                instructor = cursor.fetchone()
                if class_type is None:
                    flash("Select an active class type.", "danger")
                    return redirect(url_for("sessions"))
                if instructor is None:
                    flash("Select an active instructor.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT id FROM class_sessions "
                    "WHERE instructor_id = %s AND status = 'scheduled' "
                    "AND start_at < %s AND end_at > %s "
                    "LIMIT 1",
                    (instructor_id, end_at, start_at),
                )
                overlap = cursor.fetchone()
                if overlap:
                    flash("This instructor overlaps another class session.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "INSERT INTO class_sessions "
                    "(class_type_id, instructor_id, start_at, end_at, capacity, status) "
                    "VALUES (%s, %s, %s, %s, %s, 'scheduled')",
                    (class_type_id, instructor_id, start_at, end_at, capacity),
                )
        finally:
            connection.close()

        flash("Session created.", "success")
        return redirect(url_for("sessions"))

    @app.route("/sessions/<int:session_id>/edit", methods=["POST"])
    def edit_session(session_id):
        class_type_id = request.form.get("class_type_id")
        instructor_id = request.form.get("instructor_id")
        start_value = (request.form.get("start_at") or "").strip()
        end_value = (request.form.get("end_at") or "").strip()
        capacity_value = (request.form.get("capacity") or "").strip()

        if not class_type_id or not instructor_id:
            flash("Select a class type and instructor.", "danger")
            return redirect(url_for("sessions"))
        if not start_value or not end_value:
            flash("Start and end times are required.", "danger")
            return redirect(url_for("sessions"))

        local_datetime_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?$"
        if re.fullmatch(local_datetime_pattern, start_value) is None or re.fullmatch(
            local_datetime_pattern, end_value
        ) is None:
            flash("Enter valid start and end times.", "danger")
            return redirect(url_for("sessions"))

        try:
            start_at = datetime.fromisoformat(start_value)
            end_at = datetime.fromisoformat(end_value)
            capacity = int(capacity_value)
        except (TypeError, ValueError):
            flash("Enter valid session details.", "danger")
            return redirect(url_for("sessions"))

        if end_at <= start_at:
            flash("End time must be after start time.", "danger")
            return redirect(url_for("sessions"))
        if capacity < 1 or capacity > 65535:
            flash("Capacity must be between 1 and 65535.", "danger")
            return redirect(url_for("sessions"))

        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, start_at, status FROM class_sessions WHERE id = %s",
                    (session_id,),
                )
                session = cursor.fetchone()
                if session is None:
                    flash("Session not found.", "danger")
                    return redirect(url_for("sessions"))
                if session["status"] != "scheduled":
                    flash("Canceled sessions cannot be edited.", "danger")
                    return redirect(url_for("sessions"))
                if start_at <= app.config["NOW"]():
                    flash("Editing is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("sessions"))
                if session["start_at"] <= app.config["NOW"]():
                    flash("Editing is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT id FROM class_types "
                    "WHERE id = %s AND status = 'active'",
                    (class_type_id,),
                )
                if cursor.fetchone() is None:
                    flash("Select an active class type.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT id FROM instructors "
                    "WHERE id = %s AND status = 'active'",
                    (instructor_id,),
                )
                if cursor.fetchone() is None:
                    flash("Select an active instructor.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT COUNT(*) AS active_count, "
                    "COALESCE(SUM(is_confirmed_extra), 0) AS extra_count "
                    "FROM bookings "
                    "WHERE session_id = %s AND status = 'active'",
                    (session_id,),
                )
                counts = cursor.fetchone()
                active_booking_count = counts["active_count"]
                # A staff-confirmed extra booking may sit one above capacity (PRD),
                # so capacity can be as low as active bookings minus one in that case.
                minimum_capacity = active_booking_count - (
                    1 if counts["extra_count"] else 0
                )
                if capacity < minimum_capacity:
                    flash(
                        "Capacity cannot be lower than the active booking count "
                        "(excluding one staff-confirmed extra booking).",
                        "danger",
                    )
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT id FROM class_sessions "
                    "WHERE id != %s AND instructor_id = %s AND status = 'scheduled' "
                    "AND start_at < %s AND end_at > %s "
                    "LIMIT 1",
                    (session_id, instructor_id, end_at, start_at),
                )
                if cursor.fetchone() is not None:
                    flash("This instructor overlaps another class session.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "UPDATE class_sessions "
                    "SET class_type_id = %s, instructor_id = %s, "
                    "start_at = %s, end_at = %s, capacity = %s "
                    "WHERE id = %s",
                    (
                        class_type_id,
                        instructor_id,
                        start_at,
                        end_at,
                        capacity,
                        session_id,
                    ),
                )
        finally:
            connection.close()

        flash("Session updated.", "success")
        return redirect(url_for("sessions"))

    @app.route("/sessions/<int:session_id>/cancel", methods=["POST"])
    def cancel_session(session_id):
        connection = get_connection(app)
        now = app.config["NOW"]()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, start_at, status FROM class_sessions WHERE id = %s",
                    (session_id,),
                )
                session = cursor.fetchone()
                if session is None:
                    flash("Session not found.", "danger")
                    return redirect(url_for("sessions"))
                if session["status"] != "scheduled":
                    flash("Session is already canceled.", "danger")
                    return redirect(url_for("sessions"))
                if session["start_at"] <= now:
                    flash("Canceling is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "UPDATE bookings SET status = 'canceled', canceled_at = %s, "
                    "cancellation_source = 'session' "
                    "WHERE session_id = %s AND status = 'active'",
                    (now, session_id),
                )
                cursor.execute(
                    "UPDATE class_sessions SET status = 'canceled', canceled_at = %s "
                    "WHERE id = %s",
                    (now, session_id),
                )
        finally:
            connection.close()

        flash("Session canceled.", "success")
        return redirect(url_for("sessions"))

    @app.route("/sessions/<int:session_id>/delete", methods=["POST"])
    def delete_session(session_id):
        connection = get_connection(app)
        now = app.config["NOW"]()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, start_at, status FROM class_sessions WHERE id = %s",
                    (session_id,),
                )
                session = cursor.fetchone()
                if session is None:
                    flash("Session not found.", "danger")
                    return redirect(url_for("sessions"))
                if session["status"] != "scheduled":
                    flash("Canceled sessions cannot be permanently deleted.", "danger")
                    return redirect(url_for("sessions"))
                if session["start_at"] <= now:
                    flash("Deletion is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("sessions"))

                cursor.execute(
                    "SELECT id FROM bookings WHERE session_id = %s LIMIT 1",
                    (session_id,),
                )
                if cursor.fetchone() is not None:
                    flash(
                        "This session has booking history and cannot be permanently deleted. Cancel it instead.",
                        "danger",
                    )
                    return redirect(url_for("sessions"))

                cursor.execute("DELETE FROM class_sessions WHERE id = %s", (session_id,))
        finally:
            connection.close()

        flash("Session deleted.", "success")
        return redirect(url_for("sessions"))

    @app.route("/sessions/<int:session_id>/bookings/create", methods=["POST"])
    def create_booking(session_id):
        member_id = request.form.get("member_id")
        connection = get_connection(app)
        connection.autocommit(False)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, start_at, capacity, status "
                    "FROM class_sessions WHERE id = %s FOR UPDATE",
                    (session_id,),
                )
                session = cursor.fetchone()
                if session is None:
                    connection.rollback()
                    flash("Session not found.", "danger")
                    return redirect(url_for("sessions"))
                now = app.config["NOW"]()
                if session["status"] != "scheduled":
                    connection.rollback()
                    flash("Booking is prohibited for a canceled session.", "danger")
                    return redirect(url_for("session_roster", session_id=session_id))
                if session["start_at"] <= now:
                    connection.rollback()
                    flash("Booking is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("session_roster", session_id=session_id))

                cursor.execute(
                    "SELECT id, status FROM members WHERE id = %s FOR UPDATE",
                    (member_id,),
                )
                member = cursor.fetchone()
                if member is None:
                    connection.rollback()
                    flash("Member not found.", "danger")
                    return redirect(url_for("session_roster", session_id=session_id))
                if member["status"] != "active":
                    connection.rollback()
                    flash("Inactive members cannot receive new bookings.", "danger")
                    return redirect(url_for("session_roster", session_id=session_id))

                cursor.execute(
                    "SELECT id FROM bookings "
                    "WHERE member_id = %s AND session_id = %s AND status = 'active'",
                    (member_id, session_id),
                )
                if cursor.fetchone() is not None:
                    connection.rollback()
                    flash("This member already has an active booking for the session.", "danger")
                    return redirect(url_for("session_roster", session_id=session_id))

                cursor.execute(
                    "SELECT COUNT(*) AS active_count FROM bookings "
                    "WHERE session_id = %s AND status = 'active'",
                    (session_id,),
                )
                active_count = cursor.fetchone()["active_count"]
                confirm_extra = request.form.get("confirm_extra") == "1"
                if active_count >= session["capacity"]:
                    if not confirm_extra:
                        connection.rollback()
                        flash(
                            "This session has reached capacity. Confirm over-capacity "
                            "booking explicitly to create the exception.",
                            "danger",
                        )
                        return redirect(url_for("session_roster", session_id=session_id))
                    cursor.execute(
                        "SELECT COUNT(*) AS extra_count FROM bookings "
                        "WHERE session_id = %s AND status = 'active' "
                        "AND is_confirmed_extra = TRUE",
                        (session_id,),
                    )
                    if cursor.fetchone()["extra_count"] >= 1:
                        connection.rollback()
                        flash(
                            "This session already has one active over-capacity booking; "
                            "only one is allowed.",
                            "danger",
                        )
                        return redirect(url_for("session_roster", session_id=session_id))
                elif confirm_extra:
                    connection.rollback()
                    flash(
                        "An over-capacity confirmation is only allowed when the session "
                        "is full.",
                        "danger",
                    )
                    return redirect(url_for("session_roster", session_id=session_id))

                cursor.execute(
                    "INSERT INTO bookings "
                    "(member_id, session_id, status, is_confirmed_extra, booked_at) "
                    "VALUES (%s, %s, 'active', %s, %s)",
                    (member_id, session_id, confirm_extra, now),
                )
                connection.commit()
        except pymysql.IntegrityError:
            connection.rollback()
            flash("This member already has an active booking for the session.", "danger")
            return redirect(url_for("session_roster", session_id=session_id))
        finally:
            connection.close()

        if confirm_extra:
            flash("Over-capacity booking confirmed.", "success")
        else:
            flash("Booking created.", "success")
        return redirect(url_for("session_roster", session_id=session_id))

    @app.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
    def cancel_booking(booking_id):
        connection = get_connection(app)
        connection.autocommit(False)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT b.id, b.status, b.session_id, cs.start_at, cs.status AS session_status "
                    "FROM bookings b "
                    "JOIN class_sessions cs ON cs.id = b.session_id "
                    "WHERE b.id = %s FOR UPDATE",
                    (booking_id,),
                )
                booking = cursor.fetchone()
                if booking is None:
                    connection.rollback()
                    flash("Booking not found.", "danger")
                    return redirect(url_for("sessions"))
                if booking["status"] != "active":
                    connection.rollback()
                    flash("Booking is already canceled.", "danger")
                    return redirect(url_for("session_roster", session_id=booking["session_id"]))
                now = app.config["NOW"]()
                if booking["session_status"] != "scheduled":
                    connection.rollback()
                    flash("Canceling a booking is prohibited for a canceled session.", "danger")
                    return redirect(url_for("session_roster", session_id=booking["session_id"]))
                if booking["start_at"] <= now:
                    connection.rollback()
                    flash("Canceling is prohibited at or after the session start time.", "danger")
                    return redirect(url_for("session_roster", session_id=booking["session_id"]))

                cursor.execute(
                    "UPDATE bookings "
                    "SET status = 'canceled', canceled_at = %s, "
                    "cancellation_source = 'booking' "
                    "WHERE id = %s AND status = 'active'",
                    (now, booking_id),
                )
                connection.commit()
        finally:
            connection.close()

        flash("Booking canceled.", "success")
        return redirect(url_for("session_roster", session_id=booking["session_id"]))

    @app.route("/sessions/<int:session_id>/roster")
    def session_roster(session_id):
        connection = get_connection(app)
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT cs.id, ct.name AS class_type_name, "
                    "i.name AS instructor_name, cs.start_at, cs.end_at, "
                    "cs.capacity, cs.status "
                    "FROM class_sessions cs "
                    "JOIN class_types ct ON ct.id = cs.class_type_id "
                    "JOIN instructors i ON i.id = cs.instructor_id "
                    "WHERE cs.id = %s",
                    (session_id,),
                )
                session = cursor.fetchone()
                if session is None:
                    flash("Session not found.", "danger")
                    return redirect(url_for("sessions"))
                cursor.execute(
                    "SELECT b.id, m.name AS member_name, b.status, b.booked_at, "
                    "b.canceled_at, b.cancellation_source, b.is_confirmed_extra "
                    "FROM bookings b "
                    "JOIN members m ON m.id = b.member_id "
                    "WHERE b.session_id = %s "
                    "ORDER BY b.status, m.name",
                    (session_id,),
                )
                bookings = cursor.fetchall()
                cursor.execute(
                    "SELECT id, name FROM members "
                    "WHERE status = 'active' ORDER BY name"
                )
                active_members = cursor.fetchall()
                cursor.execute(
                    "SELECT COUNT(*) AS active_count, "
                    "COALESCE(SUM(is_confirmed_extra), 0) AS extra_count "
                    "FROM bookings "
                    "WHERE session_id = %s AND status = 'active'",
                    (session_id,),
                )
                booking_counts = cursor.fetchone()
        finally:
            connection.close()
        return render_template(
            "sessions/roster.html",
            session=session,
            bookings=bookings,
            active_members=active_members,
            booking_counts=booking_counts,
            now=app.config["NOW"](),
        )
