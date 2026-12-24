"""Lets the rest of the app use SQL Server the same way it used SQLite."""
import re
import sqlite3
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from pitwall.config import SQL_DATABASE, SQL_SERVER


def connect(db_name=SQL_DATABASE, autocommit=False):
    import pyodbc
    drivers = pyodbc.drivers()
    for name in ("ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server", "SQL Server"):
        if name in drivers:
            break
    else:
        raise RuntimeError("No SQL Server ODBC driver found. Install 'ODBC Driver 18 for SQL Server'.")
    text = f"DRIVER={{{name}}};SERVER={SQL_SERVER};DATABASE={db_name};Trusted_Connection=yes;"
    if name.startswith("ODBC"):
        text += "TrustServerCertificate=yes;"
    return pyodbc.connect(text, autocommit=autocommit)


class Row(dict):
    """A row readable by column name or by position, like sqlite3.Row."""
    def __getitem__(self, key):
        return list(self.values())[key] if isinstance(key, int) else super().__getitem__(key)


def plain(value):
    if isinstance(value, datetime):
        return value.isoformat(sep=" ", timespec="seconds")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value


def translate(sql, params):
    """Rewrite the few SQLite-only statements the app uses."""
    params = list(params)
    if sql.startswith("INSERT OR IGNORE INTO admin_unlocks"):
        return ("IF NOT EXISTS (SELECT 1 FROM admin_unlocks WHERE token=?) "
                "INSERT INTO admin_unlocks(token) VALUES(?)"), params * 2
    if "ON CONFLICT(race_id,driver_id)" in sql:
        race, driver, position, status, points = params
        return ("UPDATE results SET position=?,status=?,points=? WHERE race_id=? AND driver_id=?; "
                "IF @@ROWCOUNT=0 INSERT INTO results(race_id,driver_id,position,status,points) VALUES(?,?,?,?,?)"), [
                position, status, points, race, driver, race, driver, position, status, points]
    if sql.endswith(" LIMIT 1"):
        sql = re.sub("^SELECT", "SELECT TOP 1", sql[:-len(" LIMIT 1")])
    return sql, params


class Result:
    def __init__(self, rows):
        self.rows = rows

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return self.rows

    def __iter__(self):
        return iter(self.rows)


class Connection:
    def __init__(self):
        self.raw = connect()

    def execute(self, sql, params=()):
        import pyodbc
        sql, params = translate(sql, params)
        cursor = self.raw.cursor()
        try:
            cursor.execute(sql, params)
            rows = []
            if cursor.description:
                names = [column[0] for column in cursor.description]
                rows = [Row(zip(names, map(plain, row))) for row in cursor.fetchall()]
            while cursor.nextset():
                pass
        except pyodbc.IntegrityError as ex:
            raise sqlite3.IntegrityError(str(ex))
        except (pyodbc.DataError, pyodbc.ProgrammingError) as ex:
            raise ValueError(str(ex))
        return Result(rows)

    def commit(self):
        self.raw.commit()

    def rollback(self):
        self.raw.rollback()

    def close(self):
        self.raw.close()


def setup():
    """Create the database and its tables the first time."""
    master = connect("master", autocommit=True)
    master.cursor().execute(f"IF DB_ID(N'{SQL_DATABASE}') IS NULL CREATE DATABASE {SQL_DATABASE}")
    master.close()
    conn = connect()
    cursor = conn.cursor()
    if not cursor.execute("SELECT OBJECT_ID(N'teams')").fetchone()[0]:
        script = Path(__file__).with_name("schema_sqlserver.sql").read_text(encoding="utf-8-sig")
        for part in re.split(r"(?m)^GO\s*$", script):
            part = part.strip()
            if part and not part.startswith(("IF DB_ID", "USE ")):
                cursor.execute(part)
                while cursor.nextset():
                    pass
    cursor.execute("""IF OBJECT_ID(N'sessions') IS NULL CREATE TABLE sessions(
        token NVARCHAR(100) PRIMARY KEY, user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        expires_at NVARCHAR(30) NOT NULL)""")
    cursor.execute("""IF OBJECT_ID(N'admin_unlocks') IS NULL CREATE TABLE admin_unlocks(
        token NVARCHAR(100) PRIMARY KEY REFERENCES sessions(token) ON DELETE CASCADE)""")
    conn.commit()
    conn.close()
