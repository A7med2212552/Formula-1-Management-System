import hmac
from urllib.parse import parse_qs, urlparse
from pitwall.config import ADMIN_PAGE_PASSWORD, POINTS_BY_POSITION
from pitwall.ui.layout import app_layout, esc, form_input, select_input, table
from pitwall.results.service import calculate_points_for_race
from pitwall.database.db import database


def is_unlocked(h):
    token = h.session_token()
    with database() as c:
        return bool(c.execute("SELECT 1 FROM admin_unlocks WHERE token=?", (token,)).fetchone())


def lock_screen(user, error=""):
    body = '''<section class="app-card" style="max-width:480px"><h2>Admin password</h2><form method="post" action="/admin/unlock" class="app-form"><label class="wide">Password<input type="password" name="password" required autofocus></label><div class="wide"><button class="app-btn">Open admin page</button></div></form></section>'''
    return app_layout("Admin control", body, user, error, bool(error))


def unlock(h, user, data):
    if not hmac.compare_digest(data.get("password", "").encode(), ADMIN_PAGE_PASSWORD.encode()):
        h.send_html(lock_screen(user, "Wrong password. Try again."), 401)
        return
    with database() as c:
        c.execute("INSERT OR IGNORE INTO admin_unlocks(token) VALUES(?)", (h.session_token(),))
    h.redirect("/admin")


def admin_field(key, label, kind, value):
    """One input of an admin form. Related records are picked from a list."""
    queries = {"team_id": "SELECT id, name FROM teams ORDER BY name",
               "circuit_id": "SELECT id, name FROM circuits ORDER BY name",
               "race_id": "SELECT id, name FROM races ORDER BY round_no"}
    if key in queries:
        with database() as c:
            rows = [{"id": "", "name": "Choose..."}] + list(c.execute(queries[key]))
        return select_input(label, key, rows, value)
    if key == "status":
        rows = [{"id": s, "name": s} for s in ("upcoming", "completed", "cancelled")]
        return select_input(label, key, rows, value)
    extra = 'step="any" min="0"' if key in ("length_km", "price") else ""
    return form_input(label, key, value, kind=kind, extra=extra)


def admin_page(h, route, user):
    entity=route.strip("/").split("/")[1]
    configs={
      "teams":("Teams","teams",[("name","Team name","text"),("country","Country","text"),("color","Team color","color")]),
      "drivers":("Drivers","drivers",[("first_name","First name","text"),("last_name","Last name","text"),("code","Driver code","text"),("nationality","Nationality","text"),("car_number","Car number","number"),("team_id","Team","number")]),
      "circuits":("Circuits","circuits",[("name","Circuit name","text"),("country","Country","text"),("city","City","text"),("length_km","Length (km)","number"),("laps","Laps","number")]),
      "races":("Races","races",[("round_no","Round number","number"),("name","Race name","text"),("race_date","Race date","date"),("circuit_id","Circuit","number"),("status","Status","text")]),
      "tickets":("Tickets","tickets",[("race_id","Race","number"),("category","Category","text"),("price","Price","number"),("capacity","Capacity","number")])}
    if entity=="results":
        with database() as c:
            races=c.execute("SELECT id,name FROM races ORDER BY race_date").fetchall(); drivers=c.execute("SELECT id,first_name,last_name,code FROM drivers ORDER BY last_name").fetchall()
            results=c.execute("SELECT res.*,r.name race,d.first_name,d.last_name,d.code FROM results res JOIN races r ON r.id=res.race_id JOIN drivers d ON d.id=res.driver_id ORDER BY r.round_no,res.position").fetchall()
        race_opts=''.join(f'<option value="{r["id"]}">{esc(r["name"])}</option>' for r in races)
        driver_opts=''.join(f'<option value="{d["id"]}">{esc(d["first_name"])} {esc(d["last_name"])} ({esc(d["code"])})</option>' for d in drivers)
        form=f'''<section class="app-card"><h2>Record race result</h2><form method="post" action="/admin/results" class="app-form"><label>Race<select name="race_id" required>{race_opts}</select></label><label>Driver<select name="driver_id" required>{driver_opts}</select></label><label>Finishing position (leave blank for DNF)<input type="number" min="1" max="30" name="position"></label><label>Result status<select name="result_status"><option>Finished</option><option>DNF</option></select></label><div class="wide"><button class="app-btn">Save result & calculate points</button></div></form><p class="app-muted">Points: 1st 25, 2nd 18, 3rd 15, 4th 12, 5th 10, 6th 8, 7th 6, 8th 4, 9th 2, 10th 1; other finishers and DNF score zero.</p></section>'''
        rows=[[esc(r["race"]),f'{esc(r["first_name"])} {esc(r["last_name"])} ({esc(r["code"])})',str(r["position"] or "—"),esc(r["status"]),str(r["points"]),f'<form class="app-inline" method="post" action="/admin/results/delete" onsubmit="return confirm(\'Delete this result?\')"><input type="hidden" name="id" value="{r["id"]}"><button class="app-btn danger small">Delete</button></form>'] for r in results]
        return app_layout("Record results",form+table(["Race","Driver","Position","Status","Points","Action"],rows),user)
    if entity not in configs: return app_layout("Not found","<section class='app-card'>Unknown admin section.</section>",user)
    title,table_name,fields=configs[entity]
    query=parse_qs(urlparse(h.path).query)
    edit_id=int(query.get("id",["0"])[0]) if route.endswith("/edit") else 0
    with database() as c:
        rows=c.execute(f"SELECT * FROM {table_name} ORDER BY id DESC").fetchall()
        editing=c.execute(f"SELECT * FROM {table_name} WHERE id=?",(edit_id,)).fetchone() if edit_id else None
    form_fields=''.join(admin_field(key,label,kind,editing[key] if editing else "") for key,label,kind in fields)
    action="update" if editing else "save"
    hidden=f'<input type="hidden" name="id" value="{editing["id"]}">' if editing else ""
    heading="Edit " + title if editing else "Add " + (title[:-1] if title.endswith('s') else title)
    form=f'''<section class="app-card"><h2>{heading}</h2><form method="post" action="/admin/{entity}/{action}" class="app-form">{hidden}{form_fields}<div class="wide"><button class="app-btn">{"Update record" if editing else "Save record"}</button> <a class="app-nav-link" href="/admin/{entity}">Cancel</a></div></form></section>'''
    headers=["ID"]+[f[1] for f in fields]+["Action"]
    data=[]
    for row in rows:
        cells=[str(row["id"])]+[esc(row[f[0]]) for f in fields]
        cells.append(f'<a class="app-btn secondary small" href="/admin/{entity}/edit?id={row["id"]}">Edit</a> <form class="app-inline" method="post" action="/admin/{entity}/delete" onsubmit="return confirm(\'Delete this record?\')"><input type="hidden" name="id" value="{row["id"]}"><button class="app-btn danger small">Delete</button></form>')
        data.append(cells)
    return app_layout("Manage "+title,form+table(headers,data),user)


def home(h, user, q, route):
    if user["role"]!="admin": h.send_html(app_layout("Access denied","<section class='app-card'>Admin only.</section>",user),403); return
    body='''<div class="app-grid three"><a class="app-stat" href="/admin/teams"><strong>01</strong><span>Manage Teams</span></a><a class="app-stat" href="/admin/drivers"><strong>02</strong><span>Manage Drivers</span></a><a class="app-stat" href="/admin/circuits"><strong>03</strong><span>Manage Circuits</span></a><a class="app-stat" href="/admin/races"><strong>04</strong><span>Manage Races</span></a><a class="app-stat" href="/admin/tickets"><strong>05</strong><span>Ticket inventory</span></a><a class="app-stat" href="/admin/results"><strong>06</strong><span>Record results</span></a><a class="app-stat" href="/admin/bookings"><strong>07</strong><span>Manage bookings / payments</span></a></div><p class="app-muted">All admin changes are stored in SQLite. Deleting records referenced by bookings or results is restricted by database relationships.</p>'''
    h.send_html(app_layout("Admin control",body,user)); return


def bookings_list(h, user, q, route):
    if user["role"]!="admin": h.send_html(app_layout("Access denied","<section class='app-card'>Admin only.</section>",user),403); return
    term=q.get("q",[""])[0].strip()
    with database() as c:
        rows=c.execute("""SELECT b.*,u.full_name,u.email,r.name race_name,t.category,t.price
          FROM bookings b JOIN users u ON u.id=b.fan_id JOIN tickets t ON t.id=b.ticket_id
          JOIN races r ON r.id=t.race_id WHERE (?='' OR b.booking_code LIKE ? OR u.email LIKE ? OR u.full_name LIKE ? OR r.name LIKE ?)
          ORDER BY b.id DESC""",(term,f"%{term}%",f"%{term}%",f"%{term}%",f"%{term}%")).fetchall()
    rows_html=[]
    for b in rows:
        payment_action=f'<form method="post" action="/admin/bookings/payment"><input type="hidden" name="booking_id" value="{b["id"]}"><input type="hidden" name="payment_status" value="paid"><button class="app-btn small">Mark paid</button></form>' if b["payment_status"]=="unpaid" and b["status"]=="confirmed" else esc(b["payment_status"])
        rows_html.append([esc(b["booking_code"]),esc(b["full_name"])+"<br><small>"+esc(b["email"])+"</small>",esc(b["race_name"]),esc(b["category"]),str(b["quantity"]),esc(b["status"]),esc(b["payment_status"]),payment_action])
    search='<section class="app-card"><form method="get" action="/admin/bookings" class="app-form"><label class="wide">Search booking code, fan or race<input name="q" value="'+esc(term)+'" placeholder="PIT-... / name / email / race"></label><div class="wide"><button class="app-btn">Search</button> <a class="app-nav-link" href="/admin/bookings">Clear</a></div></form></section>'
    h.send_html(app_layout("Manage bookings and payments",search+table(["Booking","Fan","Race","Ticket","Qty","Booking status","Payment","Action"],rows_html),user)); return


def save_changes(h, user, data, route):
    if user["role"]!="admin": h.send_html(app_layout("Access denied","<section class='app-card'>Admin only.</section>",user),403); return
    parts=route.strip("/").split("/"); entity=parts[1]
    if entity=="bookings" and parts[-1]=="payment":
        booking_id=int(data.get("booking_id","0")); payment_status=data.get("payment_status","")
        if payment_status not in ("paid","unpaid"): raise ValueError("Invalid payment status.")
        with database() as c: c.execute("UPDATE bookings SET payment_status=? WHERE id=? AND status='confirmed'",(payment_status,booking_id))
        h.redirect("/admin/bookings"); return
    if entity=="results" and parts[-1]=="delete":
        with database() as c: c.execute("DELETE FROM results WHERE id=?",(int(data.get("id","0")),))
        h.redirect("/admin/results"); return
    if entity=="results":
        race_id=int(data["race_id"]); driver_id=int(data["driver_id"]); result_status=data.get("result_status","Finished")
        if result_status not in ("Finished","DNF"): raise ValueError("Invalid result status.")
        raw_position=data.get("position","").strip()
        if result_status=="DNF": position=None; points=0
        else:
            if not raw_position: raise ValueError("Enter a finishing position for a finished driver.")
            position=int(raw_position)
            if not 1<=position<=30: raise ValueError("Position must be between 1 and 30.")
            points=POINTS_BY_POSITION.get(position,0)
        with database() as c:
            c.execute("INSERT INTO results(race_id,driver_id,position,status,points) VALUES(?,?,?,?,?) ON CONFLICT(race_id,driver_id) DO UPDATE SET position=excluded.position,status=excluded.status,points=excluded.points",(race_id,driver_id,position,result_status,points))
            calculate_points_for_race(c,race_id)
            c.execute("UPDATE races SET status='completed' WHERE id=?",(race_id,))
        h.redirect("/admin/results"); return
    configs={
      "teams":("teams",["name","country","color"],["text","text","color"]),
      "drivers":("drivers",["first_name","last_name","code","nationality","car_number","team_id"],["text","text","text","text","int","int"]),
      "circuits":("circuits",["name","country","city","length_km","laps"],["text","text","text","float","int"]),
      "races":("races",["round_no","name","race_date","circuit_id","status"],["int","text","text","int","text"]),
      "tickets":("tickets",["race_id","category","price","capacity"],["int","text","float","int"])}
    if entity not in configs: raise ValueError("Unknown admin section.")
    table_name,columns,types=configs[entity]
    if parts[-1]=="save":
        values=[]
        for col,typ in zip(columns,types):
            raw=data.get(col,"").strip()
            if not raw: raise ValueError(f"{col} is required.")
            values.append(int(raw) if typ=="int" else float(raw) if typ=="float" else raw)
        with database() as c:
            marks=','.join('?' for _ in columns)
            c.execute(f"INSERT INTO {table_name}({','.join(columns)}) VALUES({marks})",values)
        h.redirect("/admin/"+entity); return
    if parts[-1]=="update":
        record_id=int(data.get("id","0")); values=[]
        for col,typ in zip(columns,types):
            raw=data.get(col,"").strip()
            if not raw: raise ValueError(f"{col} is required.")
            values.append(int(raw) if typ=="int" else float(raw) if typ=="float" else raw)
        assignments=','.join(f"{col}=?" for col in columns)
        with database() as c: c.execute(f"UPDATE {table_name} SET {assignments} WHERE id=?",values+[record_id])
        h.redirect("/admin/"+entity); return
    if parts[-1]=="delete":
        record_id=int(data.get("id","0"))
        with database() as c: c.execute(f"DELETE FROM {table_name} WHERE id=?",(record_id,))
        h.redirect("/admin/"+entity); return
    h.send_html(app_layout("Not found","<section class='app-card'>Unknown action.</section>",user),404)
