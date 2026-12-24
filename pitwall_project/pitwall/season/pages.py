from datetime import datetime
from html import escape
from pitwall.database.seed_data import DRIVERS, RACES, TEAMS, UPCOMING
from pitwall.database.db import database
from pitwall.ui.layout import page
from pitwall.ui.graphics import team_car_svg, track_svg, trophy_svg


def dashboard_page():
    top = DRIVERS[0]
    rows = ''.join(f'''<div class="row"><span>{i:02d}</span><span class="flag">{r[0][:2].upper()}</span><span class="name"><strong>{r[1]} {r[0]}</strong><small>{r[3]}</small></span><span class="pill">COMPLETED</span></div>''' for i, r in enumerate(RACES[:4], 1))
    standings = ''.join(f'''<div class="standing"><span>{i:02d}</span><i class="stripe" style="background:{d[4]}"></i><div><strong>{d[0]} {d[1]}</strong><small>{d[3]}</small></div><b>{d[7]} <small>PTS</small></b></div>''' for i, d in enumerate(DRIVERS[:4], 1))
    content = f'''<main class="content"><section class="intro"><div><p class="kicker"><span class="dot"></span> 2026 SEASON / FAN DASHBOARD</p><h1>Welcome back<span>.</span></h1><p>Your race weekend starts here. Track the championship, find your next grandstand, and book your seats.</p></div><div class="source">✓ <span><strong>ADMIN UPDATED</strong><small>Season data is entered by Race Control</small></span></div></section><section class="hero"><div class="hero-main"><div class="meta"><span class="next">NEXT ON THE GRID</span><span>ROUND 01</span></div><div class="hero-title"><p>AUSTRALIA — 07 MAR 2027</p><h2>Australian Grand Prix</h2><small>⌖ Albert Park Circuit · 5.278 km · 58 LAPS</small></div><div class="hero-actions"><a class="primary" href="#bookings">Book tickets ↗</a><a class="secondary" href="#calendar">View calendar ↓</a></div></div><div class="countdown"><p>◷ RACE STARTS IN</p><div class="timer"><div><strong>074</strong><span>DAYS</span></div><i>:</i><div><strong>12</strong><span>HRS</span></div><i>:</i><div><strong>38</strong><span>MIN</span></div></div><div class="date">15:00 LOCAL TIME</div></div><div class="track"><svg viewBox="0 0 460 220"><path d="M63 152C29 118 48 54 111 48c74-8 91 39 144 17 57-23 129-2 122 50-7 53-86 52-122 24-45-34-70 17-128 25-28 4-54 0-64-12Z"/><path d="M88 139c-25-25-9-67 38-70 55-4 71 37 128 14 42-17 88-4 84 29-4 35-57 37-91 13-40-29-63 12-111 18-23 3-40 1-48-4Z"/><circle cx="255" cy="65" r="5"/></svg></div></section><section class="metrics"><div class="metric"><span class="metric-icon">⚑</span><div><small>RACE DISTANCE</small><strong>5.278 km</strong></div><span class="note">58 LAPS</span></div><div class="metric"><span class="metric-icon">◉</span><div><small>SEASON PROGRESS</small><strong>23 <small>/ 23</small></strong></div><span class="note">ADMIN DATA</span></div><div class="metric"><span class="metric-icon">★</span><div><small>CHAMPIONSHIP LEADER</small><strong>{top[0]} {top[1]}</strong></div><span class="note">{top[7]} PTS</span></div><div class="metric"><span class="metric-icon">▣</span><div><small>YOUR BOOKINGS</small><strong>—</strong></div><span class="note">NONE YET</span></div></section><div class="columns"><section class="card" id="calendar"><div class="heading"><div><p class="kicker">THE SEASON SO FAR</p><h3>Recent results</h3></div><a href="#calendar">Full calendar ↗</a></div><div class="rows">{rows}</div></section><section class="card"><div class="heading"><div><p class="kicker">CHAMPIONSHIP</p><h3>Standings</h3></div><a href="/drivers">Full table ↗</a></div><div class="rows">{standings}</div></section></div><section class="quick-links" id="bookings"><a class="quick" href="#booking"><span class="quick-icon">▣</span><div><strong>Book your seats</strong><small>Regular and VIP tickets for upcoming races</small></div>↗</a><a class="quick" href="#help"><span class="quick-icon">?</span><div><strong>Race weekend guide</strong><small>Flags, points, tyres and track terms</small></div>↗</a><a class="quick" href="/drivers"><span class="quick-icon">♙</span><div><strong>Teams &amp; drivers</strong><small>Meet the grid competing this season</small></div>↗</a></section></main><footer class="footer"><span>© 2026 PITWALL CONTROL</span><span>ADMIN-ENTERED SEASON DATA</span><span class="ready">● SYSTEM READY</span></footer>'''
    return page("Pitwall — Fan Dashboard", content, logged_in=True)


def guide_page():
    content = '''<main class="simple-page"><div class="simple-content"><section class="simple-intro"><div><p class="kicker"><span class="dot"></span> FAN ORIENTATION / RACE CONTROL</p><h1>Know the <span>weekend.</span></h1><p>A quick guide to race weekend, championship points, flags, tyres, and ticket booking.</p></div><div class="source">⚡ <span><strong>NO LIVE TIMING</strong><small>Everything here is Admin-entered</small></span></div></section><section class="guide-hero-py"><div><p class="kicker">THE SHORT VERSION</p><h2>Follow the lights.<br><em>Understand the story.</em></h2><p>Choose a race, check its weekend details, then use the standings to see how every finish changes the championship.</p></div><div style="font-size:34px;letter-spacing:9px">● ● <span style="color:var(--acid)">●</span> ● ●</div></section><div class="guide-columns"><section class="guide-box"><h3>01 / RACE WEEKEND</h3><h2>What happens?</h2><p><b>FP1 / FP2 / FP3</b> — Practice sessions to learn the track.<br><b>QUALIFYING</b> — The fastest laps set the starting order.<br><b>RACE DAY</b> — The grid races for positions and points.</p></section><section class="guide-box"><h3>02 / THE SCOREBOARD</h3><h2>How points work</h2><ul><li>1st place: 25 points</li><li>2nd place: 18 points</li><li>3rd place: 15 points</li><li>4th to 10th: 12 down to 1 point</li></ul></section><section class="guide-box"><h3>03 / TRACK LANGUAGE</h3><h2>Flags you will see</h2><ul><li style="color:#b7ff2a">GREEN — Track is clear</li><li style="color:#ffd43b">YELLOW — Slow down, danger ahead</li><li style="color:#ff5a52">RED — Session stopped</li><li style="color:#5da9ff">BLUE — Let a faster car pass</li></ul></section><section class="guide-box"><h3>04 / TYRES</h3><h2>Soft, medium, hard</h2><p><b style="color:#ff5a52">SOFT</b> — Fastest, wears quickest.<br><b style="color:#ffd43b">MEDIUM</b> — Balanced choice.<br><b>HARD</b> — Slower, lasts longer.</p></section></div><section class="guide-box" style="margin-top:14px"><h3>05 / YOUR TICKETS</h3><h2>Book a race in three moves.</h2><p>Choose a race, choose Regular or VIP, then save your booking number. Race Control confirms payment from the Admin side.</p><a class="primary" href="/dashboard#bookings">Start a booking ↗</a></section><section class="guide-box faq"><h3>FAQ / FAN HELP</h3><h2>Good to know</h2><details open><summary>Is this live Formula 1 data?</summary><p>No. This is a season manager. The Admin enters the calendar, results, tickets, and payment state.</p></details><details><summary>When do standings change?</summary><p>After the Admin submits results, the points procedure recalculates driver and team standings.</p></details></section></div></main><footer class="footer"><span>© 2027 PITWALL CONTROL</span><span>FAN GUIDE / RACE CONTROL</span><span class="ready">● SYSTEM READY</span></footer>'''
    return page("Pitwall — Fan Guide", content, logged_in=True)


def _base_drivers_page():
    rows = ''.join(f'''<tr><td>{i:02d}</td><td><span class="portrait" style="--pc:{d[4]};border-color:{d[4]}">{d[2]}</span><strong>{d[0]} {d[1]}</strong></td><td><span class="team"><i style="background:{d[4]}"></i>{d[3]}</span></td><td>{d[5]}</td><td class="pts">{d[7]}</td></tr>''' for i, d in enumerate(DRIVERS, 1))
    content = f'''<main class="driver-page"><div class="driver-content"><p class="kicker"><span class="dot"></span> 2026 SEASON / CHAMPIONSHIP</p><h1>Drivers <span>Championship.</span></h1><div class="driver-hero"><div><p class="kicker">★ CURRENT POINTS LEADER</p><h2>Max <em>Verstappen</em></h2><small>Red Bull Racing · Dutch · #3</small></div><div style="display:flex;align-items:center;gap:18px">{trophy_svg("drivers")}<div class="driver-points">500 PTS</div></div></div><section class="table-card"><table><thead><tr><th>POS</th><th>DRIVER</th><th>TEAM</th><th>NATIONALITY</th><th>PTS</th></tr></thead><tbody>{rows}</tbody></table></section></div></main><footer class="footer"><span>© 2026 PITWALL CONTROL</span><span>DRIVER DATA / ADMIN-ENTERED</span><span class="ready">● SYSTEM READY</span></footer>'''
    return page("Pitwall — Drivers Championship", content, logged_in=True)


def _base_teams_page():
    rows = ''.join(f'''<div class="team-line"><span class="position-number">{i:02d}</span><span class="team-tile" style="border-color:{team[2]};color:{team[2]}">{team[0][:2].upper()}</span>{team_car_svg(team[2], team[0], i)}<div><strong>{escape(team[0])}</strong><small>{escape(team[1])} · {escape(team[4])}</small></div><span class="team-bar"><i style="width:{max(2, round(team[3] / max(1, TEAMS[0][3]) * 100))}%;background:{team[2]}"></i></span><strong class="team-pts">{team[3]} <small>PTS</small></strong></div>''' for i, team in enumerate(TEAMS, 1))
    content = f'''<main class="simple-page"><div class="simple-content"><section class="simple-intro"><div><p class="kicker"><span class="dot"></span> 2026 SEASON / CONSTRUCTORS</p><h1>Teams <span>Championship.</span></h1><p>Every constructor on the grid, ranked by points scored by its drivers.</p></div><div class="source">✓ <span><strong>ADMIN UPDATED</strong><small>Team standings follow Race Control data</small></span></div></section><section class="leader-card"><div style="display:flex;align-items:center;gap:18px">{trophy_svg("constructors")}<div><p class="kicker">★ CURRENT CONSTRUCTORS LEADER</p><h2>Mercedes</h2><small>Germany · George Russell · Kimi Antonelli</small></div></div><div style="display:flex;align-items:center;gap:20px">{team_car_svg("#27F4D2", "Mercedes", 63)}<div class="big-points">736 PTS</div></div></section><section class="simple-card"><div class="heading"><div><p class="kicker">FULL CONSTRUCTORS TABLE</p><h3>Team standings <small>11 constructors</small></h3></div><a href="/drivers">Compare drivers ↗</a></div>{rows}</section></div></main><footer class="footer"><span>© 2026 PITWALL CONTROL</span><span>CONSTRUCTORS DATA / ADMIN-ENTERED</span><span class="ready">● SYSTEM READY</span></footer>'''
    return page("Pitwall — Teams Championship", content, logged_in=True)


def _base_calendar_page(selected=0):
    selected = max(0, min(selected, len(UPCOMING) - 1))
    race = UPCOMING[selected]
    cards = ''.join(f'''<a class="race-card" href="/calendar?race={i}"><span class="date">{r[0]} · {r[5]}</span>{track_svg(r[8])}<b>{escape(r[1].replace(" Grand Prix", " GP"))}</b><small>{escape(r[2])} · {escape(r[4])}</small></a>''' for i, r in enumerate(UPCOMING))
    content = f'''<main class="simple-page"><div class="simple-content"><section class="simple-intro"><div><p class="kicker"><span class="dot"></span> 2027 SEASON / RACE CALENDAR</p><h1>Upcoming <span>races.</span></h1><p>Choose a round to see its country, circuit profile, and ticket-ready race weekend details.</p></div><div class="source">◷ <span><strong>ADMIN PLANNED</strong><small>Dates and circuits are entered by Race Control</small></span></div></section><section class="race-feature"><div class="race-copy"><span class="next">NEXT ON THE GRID</span><p>{escape(race[2])} — {race[5]}</p><h2>{escape(race[1])}</h2><small>⌖ {escape(race[4])} · {escape(race[3])}</small><div class="hero-actions" style="margin-top:25px"><a class="primary" href="/dashboard#bookings">Book tickets ↗</a><span class="secondary">{race[7]} LAPS · {race[6]}</span></div></div><div class="map-box">{track_svg(race[8])}<small>TRACK MAP / <b style="color:var(--acid)">{escape(race[3]).upper()}</b></small></div></section><p class="kicker">THE NEXT FIVE</p><h2 style="margin:0 0 14px">Choose your weekend</h2><section class="race-grid">{cards}</section><section class="simple-card"><div class="heading"><div><p class="kicker">SEASON ARCHIVE</p><h3>Completed rounds</h3></div><span class="source" style="padding:8px">ADMIN ENTERED</span></div><div class="rows">{''.join(f'<div class="row"><span>{r[0]}</span><span class="flag">{r[2][:2].upper()}</span><span class="name"><strong>{r[1]}</strong><small>{r[2]}</small></span><span class="pill">{r[3]}</span></div>' for r in RACES[-5:][::-1])}</div></section></div></main><footer class="footer"><span>© 2027 PITWALL CONTROL</span><span>CALENDAR / REAL SVG TRACK MAPS · RACETRACKSAPI</span><span class="ready">● SYSTEM READY</span></footer>'''
    return page("Pitwall — Upcoming Races", content, logged_in=True)


def drivers_page():
    global DRIVERS
    with database() as c:
        rows=c.execute("""SELECT d.first_name,d.last_name,d.code,t.name team,COALESCE(t.color,'#b7ff2a') color,
          d.nationality,d.car_number,COALESCE(SUM(res.points),0) points
          FROM drivers d LEFT JOIN teams t ON t.id=d.team_id LEFT JOIN results res ON res.driver_id=d.id
          GROUP BY d.id,d.first_name,d.last_name,d.code,t.name,t.color,d.nationality,d.car_number ORDER BY points DESC,d.last_name""").fetchall()
    DRIVERS=[(r["first_name"],r["last_name"],r["code"],r["team"] or "Unassigned",r["color"],r["nationality"],r["car_number"],r["points"]) for r in rows]
    return _base_drivers_page()


def teams_page():
    global TEAMS
    with database() as c:
        rows=c.execute("""SELECT t.id,t.name,t.country,t.color,COALESCE(SUM(res.points),0) points
          FROM teams t LEFT JOIN drivers d ON d.team_id=t.id LEFT JOIN results res ON res.driver_id=d.id
          GROUP BY t.id,t.name,t.country,t.color ORDER BY points DESC,t.name""").fetchall()
        members={}
        for d in c.execute("SELECT team_id,first_name,last_name FROM drivers ORDER BY last_name").fetchall():
            members.setdefault(d["team_id"],[]).append(f'{d["first_name"]} {d["last_name"]}')
    TEAMS=[(r["name"],r["country"],r["color"],r["points"]," · ".join(members.get(r["id"],[])) or "No drivers assigned") for r in rows]
    return _base_teams_page()


def calendar_page(selected=0):
    global UPCOMING
    with database() as c:
        rows=c.execute("""SELECT r.round_no,r.name,r.race_date,r.status,ci.name circuit,ci.country,ci.city,ci.length_km,ci.laps
          FROM races r LEFT JOIN circuits ci ON ci.id=r.circuit_id ORDER BY r.race_date""").fetchall()
    track_keys={r[4]:r[8] for r in UPCOMING}
    dynamic=[]
    for r in rows:
        dynamic.append((f"R{r['round_no']:02d}",r["name"],r["country"] or "TBA",r["city"] or "TBA",r["circuit"] or "Circuit TBA",
          datetime.strptime(r["race_date"],"%Y-%m-%d").strftime("%d %b %Y").upper(),f"{r['length_km'] or 0:.3f} km",r["laps"] or 0,track_keys.get(r["circuit"],"albert")))
    if dynamic: UPCOMING=dynamic
    return _base_calendar_page(selected)
