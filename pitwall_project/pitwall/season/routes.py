from datetime import date, datetime
from pitwall.season.pages import calendar_page, dashboard_page, drivers_page, guide_page, teams_page
from pitwall.database.db import database
from pitwall.ui.layout import esc


def dashboard(h, user, q, route):
    original=dashboard_page()
    with database() as c:
        next_race=c.execute("SELECT r.*,ci.name circuit,ci.country,ci.length_km,ci.laps FROM races r LEFT JOIN circuits ci ON ci.id=r.circuit_id WHERE r.status='upcoming' AND r.race_date>=? ORDER BY r.race_date LIMIT 1",(date.today().isoformat(),)).fetchone()
    if next_race:
        race_date=datetime.strptime(next_race["race_date"],"%Y-%m-%d").strftime("%d %b %Y").upper()
        original=original.replace("AUSTRALIA — 07 MAR 2027",f'{esc(next_race["country"] or "TBA").upper()} — {race_date}')
        original=original.replace("Australian Grand Prix",esc(next_race["name"]))
        original=original.replace("Albert Park Circuit · 5.278 km · 58 LAPS",f'{esc(next_race["circuit"] or "Circuit TBA")} · {next_race["length_km"] or 0:.3f} km · {next_race["laps"] or 0} LAPS')
    quick='<section class="quick-links"><a class="quick" href="/book"><span class="quick-icon">▣</span><div><strong>Book tickets</strong><small>Reserve race seats</small></div></a><a class="quick" href="/bookings"><span class="quick-icon">⌁</span><div><strong>My bookings</strong><small>View or cancel reservations</small></div></a><a class="quick" href="/standings"><span class="quick-icon">★</span><div><strong>Live standings</strong><small>Calculated from saved results</small></div></a><a class="quick" href="/results"><span class="quick-icon">⚑</span><div><strong>Race results</strong><small>View recorded classifications</small></div></a></section>'
    if user["role"]=="admin": quick += '<section class="quick-links"><a class="quick" href="/admin"><span class="quick-icon">⚙</span><div><strong>Admin control</strong><small>Manage the season database</small></div></a></section>'
    original=original.replace('</main>',quick+'</main>',1)
    h.send_html(original); return


def drivers(h, user, q, route):
    h.send_html(drivers_page())
    return


def teams(h, user, q, route):
    h.send_html(teams_page())
    return


def calendar(h, user, q, route):
    try: idx=int(q.get("race",[0])[0])
    except ValueError: idx=0
    h.send_html(calendar_page(idx)); return


def guide(h, user, q, route):
    h.send_html(guide_page())
    return
