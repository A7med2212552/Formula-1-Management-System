from html import escape
from pitwall.ui.styles import APP_CSS, CSS, EXTRA_CSS


def page(title, content, logged_in=False):
    nav = ''
    if logged_in:
        nav = '''<header class="header"><a class="brand" href="/dashboard"><span class="badge">F1</span><span class="brand-copy"><strong>PITWALL</strong><small>RACE CONTROL</small></span></a><nav class="nav"><a href="/dashboard">Home</a><a href="/calendar">Calendar</a><a href="/drivers">Drivers</a><a href="/teams">Teams</a><a href="/bookings">My bookings</a><a href="/results">Results</a><a href="/admin">Admin</a><a href="/guide">Fan guide</a></nav><div class="actions"><a class="signout" href="/logout">Log out</a></div></header>'''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{CSS}{EXTRA_CSS}{APP_CSS}</style></head><body><div class="shell">{nav}{content}</div></body></html>'''


def esc(value):
    return escape(str(value if value is not None else ""))


def flash_box(message="", error=False):
    if not message: return ""
    return f'<div class="app-alert{" error" if error else ""}">{esc(message)}</div>'


def form_input(label, name, value="", kind="text", required=True, extra=""):
    req = "required" if required else ""
    return f'<label>{esc(label)}<input type="{kind}" name="{esc(name)}" value="{esc(value)}" {req} {extra}></label>'


def select_input(label, name, rows, selected=None, value_key="id", label_key="name", required=True):
    opts = ''.join(f'<option value="{esc(r[value_key])}" {"selected" if str(r[value_key])==str(selected) else ""}>{esc(r[label_key])}</option>' for r in rows)
    return f'<label>{esc(label)}<select name="{esc(name)}" {"required" if required else ""}>{opts}</select></label>'


def app_layout(title, body, user=None, message="", error=False):
    content = f'''<main class="app-content"><p class="kicker"><span class="dot"></span> PITWALL / RACE CONTROL</p><h1 class="app-title">{esc(title)}<span>.</span></h1>{flash_box(message,error)}{body}</main>'''
    return page("Pitwall — " + title, content, logged_in=bool(user))


def table(headers, rows):
    return '<div class="app-card"><table class="app-table"><thead><tr>'+''.join(f'<th>{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{cell}</td>' for cell in row)+'</tr>' for row in rows)+'</tbody></table></div>'
