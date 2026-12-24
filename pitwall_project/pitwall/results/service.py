from pitwall.config import POINTS_BY_POSITION
from pitwall.database.db import database


def calculate_points_for_race(c, race_id):
    rows = c.execute("SELECT id,position FROM results WHERE race_id=?", (race_id,)).fetchall()
    for row in rows:
        c.execute("UPDATE results SET points=? WHERE id=?", (POINTS_BY_POSITION.get(row["position"],0) if row["position"] else 0,row["id"]))


def standings_data():
    with database() as c:
        drivers = c.execute("""SELECT d.id,d.first_name,d.last_name,d.code,t.name team,t.color,
          COALESCE(SUM(res.points),0) points FROM drivers d LEFT JOIN teams t ON t.id=d.team_id
          LEFT JOIN results res ON res.driver_id=d.id GROUP BY d.id,d.first_name,d.last_name,d.code,t.name,t.color ORDER BY points DESC,d.last_name""").fetchall()
        teams = c.execute("""SELECT t.id,t.name,t.country,t.color,COALESCE(SUM(res.points),0) points
          FROM teams t LEFT JOIN drivers d ON d.team_id=t.id LEFT JOIN results res ON res.driver_id=d.id
          GROUP BY t.id,t.name,t.country,t.color ORDER BY points DESC,t.name""").fetchall()
        return drivers, teams
