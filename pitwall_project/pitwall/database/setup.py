from datetime import datetime
from pitwall.config import SQL_SERVER
from pitwall.database import sqlserver
from pitwall.config import DB_PATH, DEMO_EMAIL, DEMO_PASSWORD
from pitwall.database.seed_data import DRIVERS, TEAMS, UPCOMING
from pitwall.database.db import database
from pitwall.auth.security import hash_password


def init_db():
    if SQL_SERVER:
        sqlserver.setup()
        return
    DB_PATH.parent.mkdir(exist_ok=True)
    with database() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'fan' CHECK(role IN ('admin','fan')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS sessions(
          token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          expires_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS teams(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE COLLATE NOCASE,
          country TEXT NOT NULL, color TEXT NOT NULL DEFAULT '#b7ff2a');
        CREATE TABLE IF NOT EXISTS drivers(
          id INTEGER PRIMARY KEY AUTOINCREMENT, first_name TEXT NOT NULL, last_name TEXT NOT NULL,
          code TEXT NOT NULL UNIQUE COLLATE NOCASE, nationality TEXT NOT NULL DEFAULT '',
          car_number INTEGER NOT NULL UNIQUE, team_id INTEGER REFERENCES teams(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS circuits(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE COLLATE NOCASE,
          country TEXT NOT NULL, city TEXT NOT NULL DEFAULT '', length_km REAL NOT NULL DEFAULT 0,
          laps INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS races(
          id INTEGER PRIMARY KEY AUTOINCREMENT, round_no INTEGER NOT NULL UNIQUE,
          name TEXT NOT NULL, race_date TEXT NOT NULL, circuit_id INTEGER REFERENCES circuits(id) ON DELETE SET NULL,
          status TEXT NOT NULL DEFAULT 'upcoming' CHECK(status IN ('upcoming','completed','cancelled')));
        CREATE TABLE IF NOT EXISTS tickets(
          id INTEGER PRIMARY KEY AUTOINCREMENT, race_id INTEGER NOT NULL REFERENCES races(id) ON DELETE CASCADE,
          category TEXT NOT NULL, price REAL NOT NULL CHECK(price>=0), capacity INTEGER NOT NULL CHECK(capacity>=0),
          UNIQUE(race_id,category));
        CREATE TABLE IF NOT EXISTS bookings(
          id INTEGER PRIMARY KEY AUTOINCREMENT, booking_code TEXT NOT NULL UNIQUE,
          fan_id INTEGER NOT NULL REFERENCES users(id), ticket_id INTEGER NOT NULL REFERENCES tickets(id),
          quantity INTEGER NOT NULL CHECK(quantity>0), status TEXT NOT NULL DEFAULT 'confirmed'
          CHECK(status IN ('confirmed','cancelled')), payment_status TEXT NOT NULL DEFAULT 'unpaid'
          CHECK(payment_status IN ('unpaid','paid')), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS results(
          id INTEGER PRIMARY KEY AUTOINCREMENT, race_id INTEGER NOT NULL REFERENCES races(id) ON DELETE CASCADE,
          driver_id INTEGER NOT NULL REFERENCES drivers(id) ON DELETE CASCADE,
          position INTEGER CHECK(position BETWEEN 1 AND 30), status TEXT NOT NULL DEFAULT 'Finished'
          CHECK(status IN ('Finished','DNF')), points INTEGER NOT NULL DEFAULT 0,
          UNIQUE(race_id,driver_id), UNIQUE(race_id,position));
        CREATE TABLE IF NOT EXISTS admin_unlocks(
          token TEXT PRIMARY KEY REFERENCES sessions(token) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS idx_bookings_fan ON bookings(fan_id);
        CREATE INDEX IF NOT EXISTS idx_results_race ON results(race_id);
        """)
        # Seed administrator only once. Change the password after first local login.
        if not c.execute("SELECT 1 FROM users WHERE email=?", ("admin@pitwall.local",)).fetchone():
            c.execute("INSERT INTO users(full_name,email,password_hash,role) VALUES(?,?,?,?)",
                      ("Pitwall Administrator", "admin@pitwall.local", hash_password("Admin123!"), "admin"))
        if not c.execute("SELECT 1 FROM users WHERE email=?", (DEMO_EMAIL,)).fetchone():
            c.execute("INSERT INTO users(full_name,email,password_hash,role) VALUES(?,?,?,'fan')",
                      ("Demo Fan", DEMO_EMAIL, hash_password(DEMO_PASSWORD)))
        if c.execute("SELECT COUNT(*) FROM teams").fetchone()[0] == 0:
            for team in TEAMS:
                c.execute("INSERT INTO teams(name,country,color) VALUES(?,?,?)", team[:3])
        if c.execute("SELECT COUNT(*) FROM drivers").fetchone()[0] == 0:
            team_ids = {r["name"]: r["id"] for r in c.execute("SELECT id,name FROM teams")}
            for d in DRIVERS:
                c.execute("INSERT INTO drivers(first_name,last_name,code,nationality,car_number,team_id) VALUES(?,?,?,?,?,?)",
                          (d[0], d[1], d[2], d[5], d[6], team_ids.get(d[3])))
        if c.execute("SELECT COUNT(*) FROM circuits").fetchone()[0] == 0:
            seen = set()
            for race in UPCOMING:
                key = race[4]
                if key not in seen:
                    seen.add(key)
                    length = float(race[6].split()[0])
                    c.execute("INSERT INTO circuits(name,country,city,length_km,laps) VALUES(?,?,?,?,?)",
                              (race[4], race[2], race[3], length, race[7]))
        if c.execute("SELECT COUNT(*) FROM races").fetchone()[0] == 0:
            circuit_ids = {r["name"]: r["id"] for r in c.execute("SELECT id,name FROM circuits")}
            for i, race in enumerate(UPCOMING, 1):
                race_date = datetime.strptime(race[5], "%d %b %Y").date().isoformat()
                c.execute("INSERT INTO races(round_no,name,race_date,circuit_id,status) VALUES(?,?,?,?,?)",
                          (i, race[1], race_date, circuit_ids.get(race[4]), "upcoming"))
        if c.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0:
            for race in c.execute("SELECT id FROM races").fetchall():
                c.execute("INSERT INTO tickets(race_id,category,price,capacity) VALUES(?,?,?,?)", (race["id"],"Regular",120.0,500))
                c.execute("INSERT INTO tickets(race_id,category,price,capacity) VALUES(?,?,?,?)", (race["id"],"VIP",450.0,100))
