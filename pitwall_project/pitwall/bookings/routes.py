from datetime import date
import uuid
from pitwall.ui.layout import app_layout, esc, table
from pitwall.database.db import database
from pitwall.bookings.service import get_ticket_availability


def my_bookings(h, user, q, route):
    with database() as c:
        rows=c.execute("""SELECT b.*,r.name race_name,r.race_date,t.category,t.price FROM bookings b JOIN tickets t ON t.id=b.ticket_id JOIN races r ON r.id=t.race_id WHERE b.fan_id=? ORDER BY b.id DESC""",(user["id"],)).fetchall()
    data=[]
    for b in rows:
        action=f'<form class="app-inline" method="post" action="/booking/cancel"><input type="hidden" name="booking_id" value="{b["id"]}"><button class="app-btn danger small">Cancel</button></form>' if b["status"]=="confirmed" and b["race_date"]>date.today().isoformat() else "—"
        data.append([esc(b["booking_code"]),esc(b["race_name"]),esc(b["category"]),str(b["quantity"]),f'{b["price"]*b["quantity"]:.2f}',esc(b["status"])+" / "+esc(b["payment_status"]),action])
    body=table(["Booking","Race","Ticket","Qty","Total","Booking / Payment","Action"],data) if data else '<section class="app-card app-muted">You have no bookings yet. Visit the calendar to choose a race.</section>'
    h.send_html(app_layout("My bookings",body+'<a class="app-btn" href="/calendar">Browse races</a>',user)); return


def book_form(h, user, q, route):
    with database() as c:
        races=c.execute("SELECT id,name,race_date FROM races WHERE status='upcoming' AND race_date>=? ORDER BY race_date",(date.today().isoformat(),)).fetchall()
        tickets=c.execute("SELECT t.id,t.category,t.price,t.capacity,r.name race_name FROM tickets t JOIN races r ON r.id=t.race_id WHERE r.status='upcoming' AND r.race_date>? ORDER BY r.race_date,t.price",(date.today().isoformat(),)).fetchall()
    opts=''.join(f'<option value="{t["id"]}">{esc(t["race_name"])} — {esc(t["category"])} (${t["price"]:.2f}, capacity {t["capacity"]})</option>' for t in tickets)
    body=f'''<section class="app-card"><form method="post" action="/book" class="app-form"><label class="wide">Race / ticket category<select name="ticket_id" required>{opts}</select></label><label>Quantity<input type="number" name="quantity" min="1" max="10" value="1" required></label><div class="wide"><button class="app-btn">Confirm reservation</button></div></form><p class="app-muted">This academic prototype records a reservation only; it does not process online payments.</p></section>'''
    h.send_html(app_layout("Book tickets",body,user)); return


def book(h, user, data, route):
    ticket_id=int(data.get("ticket_id","0")); quantity=int(data.get("quantity","0"))
    if quantity<1 or quantity>10: raise ValueError("Quantity must be between 1 and 10.")
    with database() as c:
        ticket,available=get_ticket_availability(c,ticket_id)
        if not ticket or ticket["race_date"]<date.today().isoformat() or ticket["race_date"]==date.today().isoformat(): raise ValueError("This race is no longer available for booking.")
        if quantity>available: raise ValueError(f"Only {available} tickets remain in this category.")
        code="PIT-"+uuid.uuid4().hex[:10].upper()
        c.execute("INSERT INTO bookings(booking_code,fan_id,ticket_id,quantity) VALUES(?,?,?,?)",(code,user["id"],ticket_id,quantity))
    h.redirect("/bookings"); return


def cancel(h, user, data, route):
    booking_id=int(data.get("booking_id","0"))
    with database() as c:
        row=c.execute("SELECT b.*,r.race_date FROM bookings b JOIN tickets t ON t.id=b.ticket_id JOIN races r ON r.id=t.race_id WHERE b.id=? AND b.fan_id=?",(booking_id,user["id"])).fetchone()
        if not row or row["status"]!="confirmed": raise ValueError("Booking not found or already cancelled.")
        if row["race_date"]<=date.today().isoformat(): raise ValueError("Bookings cannot be cancelled on or after race day.")
        c.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(booking_id,))
    h.redirect("/bookings"); return
