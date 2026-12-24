from contextlib import contextmanager
import sqlite3
from pitwall.config import DB_PATH, SQL_SERVER
from pitwall.database import sqlserver


@contextmanager
def database():
    if SQL_SERVER:
        conn = sqlserver.Connection()
    else:
        conn = sqlite3.connect(DB_PATH, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
