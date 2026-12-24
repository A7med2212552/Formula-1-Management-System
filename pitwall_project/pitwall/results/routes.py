from pitwall.ui.layout import app_layout, esc, table
from pitwall.database.db import database
from pitwall.results.service import standings_data


def results(h, user, q, route):
    with database() as c:
        rows=c.execute("""SELECT r.name race,r.race_date,d.first_name,d.last_name,d.code,t.name team,res.position,res.status,res.points
          FROM results res JOIN races r ON r.id=res.race_id JOIN drivers d ON d.id=res.driver_id
          LEFT JOIN teams t ON t.id=d.team_id ORDER BY r.race_date DESC,CASE WHEN res.position IS NULL THEN 1 ELSE 0 END,res.position""").fetchall()
    data=[[esc(x["race"]),esc(x["race_date"]),f'{esc(x["first_name"])} {esc(x["last_name"])} ({esc(x["code"])})',esc(x["team"]),str(x["position"] or "—"),esc(x["status"]),str(x["points"])] for x in rows]
    body=table(["Race","Date","Driver","Team","Position","Status","Points"],data) if data else '<section class="app-card app-muted">No race results have been entered yet. Results appear here after Race Control records a classification.</section>'
    h.send_html(app_layout("Race results",body,user)); return


def standings(h, user, q, route):
    ds,ts=standings_data()
    dr=table(["Pos","Driver","Team","Points"],[[str(i),f'{esc(d["first_name"])} {esc(d["last_name"])} ({esc(d["code"])})',esc(d["team"]),str(d["points"])] for i,d in enumerate(ds,1)])
    tr=table(["Pos","Team","Country","Points"],[[str(i),esc(t["name"]),esc(t["country"]),str(t["points"])] for i,t in enumerate(ts,1)])
    h.send_html(app_layout("Championship standings",'<h2>Drivers</h2>'+dr+'<h2>Constructors</h2>'+tr,user)); return
