from http.cookies import SimpleCookie
import re
from pitwall.ui.layout import app_layout
from pitwall.auth.security import create_session, hash_password, verify_password
from pitwall.database.db import database
from pitwall.auth.pages import login_page


def show_login(h, user, q, route):
    login_html=login_page()
    login_html=login_html.replace('</form>', '</form><p class="demo-hint">New fan? <a href="/register">Create an account</a></p>')
    h.send_html(login_html); return


def show_register(h, user, q, route):
    body='''<section class="app-card" style="max-width:600px"><h2>Create your fan account</h2><form method="post" action="/register" class="app-form"><label>Full name<input name="full_name" required maxlength="100"></label><label>Email<input name="email" type="email" required maxlength="160"></label><label class="wide">Password<input name="password" type="password" required minlength="8"></label><div class="wide"><button class="app-btn">Register</button> <a class="app-nav-link" href="/login">Back to login</a></div></form></section>'''
    h.send_html(app_layout("Fan registration",body)); return


def logout(h, user, q, route):
    jar=SimpleCookie()
    try: jar.load(h.headers.get("Cookie","")); token=jar.get("pitwall_session")
    except Exception: token=None
    if token:
        with database() as c: c.execute("DELETE FROM sessions WHERE token=?",(token.value,))
    expired=SimpleCookie(); expired["pitwall_session"]=""; expired["pitwall_session"]["path"]="/"; expired["pitwall_session"]["max-age"]=0
    h.redirect("/login",expired.output(header="").strip()); return


def register(h, user, data, route):
    name=data.get("full_name","").strip(); email=data.get("email","").strip().lower(); password=data.get("password","")
    if len(name)<2 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email) or len(password)<8:
        h.send_html(app_layout("Fan registration","<section class='app-card'>Enter a valid name, email and password of at least 8 characters.</section>"),400); return
    with database() as c: c.execute("INSERT INTO users(full_name,email,password_hash,role) VALUES(?,?,?,'fan')",(name,email,hash_password(password)))
    with database() as c: uid=c.execute("SELECT id FROM users WHERE email=?",(email,)).fetchone()[0]
    h.redirect("/dashboard",create_session(uid)); return


def login(h, user, data, route):
    email=data.get("email","").strip().lower(); password=data.get("password","")
    with database() as c: row=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    if row and verify_password(password,row["password_hash"]): h.redirect("/dashboard",create_session(row["id"])); return
    h.send_html(app_layout("Sign in","<section class='app-card'>Invalid email or password. <a href='/login'>Try again</a>.</section>"),401); return
