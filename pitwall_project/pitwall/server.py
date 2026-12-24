from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlparse
import sqlite3
import webbrowser
from pitwall.config import HOST, PORT
from pitwall.ui.layout import app_layout, esc
from pitwall.auth.security import current_user_from_token
from pitwall.database.setup import init_db
from pitwall.auth import routes as auth
from pitwall.season import routes as season
from pitwall.results import routes as results
from pitwall.bookings import routes as bookings
from pitwall.admin import routes as admin


PUBLIC_GET = {"/login": auth.show_login, "/register": auth.show_register, "/logout": auth.logout}
USER_GET = {"/dashboard": season.dashboard, "/drivers": season.drivers, "/teams": season.teams,
            "/calendar": season.calendar, "/guide": season.guide, "/results": results.results,
            "/standings": results.standings, "/bookings": bookings.my_bookings, "/book": bookings.book_form}
PUBLIC_POST = {"/register": auth.register, "/login": auth.login}
USER_POST = {"/book": bookings.book, "/booking/cancel": bookings.cancel}


class F1Handler(BaseHTTPRequestHandler):
    def session_token(self):
        jar = SimpleCookie()
        try: jar.load(self.headers.get("Cookie", ""))
        except Exception: return None
        morsel = jar.get("pitwall_session")
        return morsel.value if morsel else None

    def current_user(self):
        return current_user_from_token(self.session_token())

    def send_html(self, document, status=200, extra_headers=None):
        body = document.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for k,v in (extra_headers or {}).items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)

    def redirect(self, location, cookie=None):
        self.send_response(303); self.send_header("Location",location)
        if cookie: self.send_header("Set-Cookie",cookie)
        self.end_headers()

    def form(self):
        try:
            length = min(int(self.headers.get("Content-Length","0")), 1_000_000)
            return {k:v[0] for k,v in parse_qs(self.rfile.read(length).decode("utf-8")).items()}
        except Exception: return {}

    def admin_allowed(self, user):
        """Admin role first, then the admin page password."""
        if user["role"] != "admin":
            self.send_html(app_layout("Access denied", "<section class='app-card'>Admin only.</section>", user), 403)
            return False
        return True

    def not_found(self, user, text="Page not found."):
        self.send_html(app_layout("Not found", f"<section class='app-card'>{text}</section>", user), 404)

    def do_GET(self):
        parsed = urlparse(self.path); route = parsed.path; q = parse_qs(parsed.query)
        user = self.current_user()
        if route == "/":
            self.redirect("/dashboard" if user else "/login"); return
        if route in PUBLIC_GET:
            PUBLIC_GET[route](self, user, q, route); return
        if not user:
            self.redirect("/login"); return
        if route == "/admin" or route.startswith("/admin/"):
            if not self.admin_allowed(user): return
            if not admin.is_unlocked(self):
                self.send_html(admin.lock_screen(user)); return
            if route == "/admin": admin.home(self, user, q, route)
            elif route == "/admin/bookings": admin.bookings_list(self, user, q, route)
            else: self.send_html(admin.admin_page(self, route, user))
            return
        if route in USER_GET:
            USER_GET[route](self, user, q, route); return
        self.not_found(user)

    def do_POST(self):
        route = urlparse(self.path).path; data = self.form(); user = self.current_user()
        try:
            if route in PUBLIC_POST:
                PUBLIC_POST[route](self, user, data, route); return
            if not user:
                self.redirect("/login"); return
            if route.startswith("/admin/"):
                if not self.admin_allowed(user): return
                if route == "/admin/unlock": admin.unlock(self, user, data)
                elif not admin.is_unlocked(self): self.send_html(admin.lock_screen(user), 403)
                else: admin.save_changes(self, user, data, route)
                return
            if route in USER_POST:
                USER_POST[route](self, user, data, route); return
            self.not_found(user, "Unknown action.")
        except sqlite3.IntegrityError as ex:
            self.send_html(app_layout("Unable to save",f'<section class="app-card">The record conflicts with existing data or is referenced by another record.<p class="app-muted">{esc(ex)}</p><a class="app-btn" href="/admin">Back to Admin</a></section>',user),400)
        except (ValueError,KeyError,TypeError) as ex:
            self.send_html(app_layout("Check your input",f'<section class="app-card">{esc(ex)}<p><a class="app-btn" href="/dashboard">Back to dashboard</a></p></section>',user),400)

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")


def main():
    init_db()
    server = HTTPServer((HOST, PORT), F1Handler)
    url = f"http://{HOST}:{PORT}/login"
    print("PITWALL Formula 1 Management System")
    print(f"Open: {url}")
    print("Press Ctrl+C to stop.")
    try:
        webbrowser.open(url)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
