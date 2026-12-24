from html import escape
from pitwall.ui.layout import page


def login_page(error=""):
    error_html = f'<div class="error">{escape(error)}</div>' if error else ''
    content = f'''<main class="login-wrap"><section class="login-card"><div class="login-art"><div class="brand"><span class="badge">F1</span><span class="brand-copy"><strong>PITWALL</strong><small>RACE CONTROL</small></span></div><p class="kicker" style="margin-top:55px"><span class="dot"></span> FORMULA 1 DIGITAL PADDOCK</p><h1>Ready for<br><span>the next lap?</span></h1><p>Your season, your seats, your race weekend — all in one place.</p></div><div class="login-form"><h2>Sign in</h2><p>Access your Fan Dashboard.</p><form method="post" action="/login"><div class="field"><label>Email</label><input name="email" type="email" placeholder="fan@pitwall.com" required></div><div class="field"><label>Password</label><input name="password" type="password" placeholder="••••••••" required></div>{error_html}<button class="login-submit" type="submit">Enter race control →</button></form><div class="demo-hint"><strong>Local demo login</strong><br>Email: fan@pitwall.com<br>Password: f1fan123</div></div></section></main>'''
    return page("Pitwall — Sign in", content)
