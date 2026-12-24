def get_ticket_availability(c, ticket_id):
    ticket = c.execute("SELECT t.*,r.race_date,r.name race_name FROM tickets t JOIN races r ON r.id=t.race_id WHERE t.id=?", (ticket_id,)).fetchone()
    if not ticket: return None, 0
    sold = c.execute("SELECT COALESCE(SUM(quantity),0) FROM bookings WHERE ticket_id=? AND status='confirmed'", (ticket_id,)).fetchone()[0]
    return ticket, max(0, ticket["capacity"]-sold)
