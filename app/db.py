import pymysql


def get_connection(app):
    return pymysql.connect(
        host=app.config["MYSQL_HOST"],
        port=app.config["MYSQL_PORT"],
        user=app.config["MYSQL_USER"],
        password=app.config["MYSQL_PASSWORD"],
        database=app.config["MYSQL_DATABASE"],
        charset="utf8mb4",
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
    )


def get_server_connection(app, database=None):
    kwargs = {
        "host": app.config["MYSQL_HOST"],
        "port": app.config["MYSQL_PORT"],
        "user": app.config["MYSQL_USER"],
        "password": app.config["MYSQL_PASSWORD"],
        "charset": "utf8mb4",
        "autocommit": True,
        "cursorclass": pymysql.cursors.DictCursor,
    }
    if database:
        kwargs["database"] = database
    return pymysql.connect(**kwargs)


def load_sql_file(app, path, database):
    connection = get_server_connection(app, database)
    sql = open(path, "r", encoding="utf-8").read()
    statements = [statement.strip() for statement in sql.split(";") if statement.strip()]
    try:
        with connection.cursor() as cursor:
            # seed.sql uses @now; take it from the app clock, not MySQL's NOW().
            cursor.execute("SET @now = %s", (app.config["NOW"]().replace(microsecond=0),))
            for statement in statements:
                cursor.execute(statement)
    finally:
        connection.close()


def healthcheck(app):
    connection = get_connection(app)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    finally:
        connection.close()
