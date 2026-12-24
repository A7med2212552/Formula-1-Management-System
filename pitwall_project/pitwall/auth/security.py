from http.cookies import SimpleCookie
from datetime import datetime, timedelta
import hashlib
import hmac
import secrets
from pitwall.config import SESSION_DAYS
from pitwall.database.db import database


def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 180000)
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        calculated = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 180000).hex()
        return hmac.compare_digest(calculated, digest_hex)
    except (ValueError, TypeError):
        return False


def current_user_from_token(token):
    if not token: return None
    with database() as c:
        row = c.execute("SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires_at>?", (token, datetime.now().isoformat(timespec="seconds"))).fetchone()
        return dict(row) if row else None


def create_session(user_id):
    token = secrets.token_urlsafe(32)
    expiry = (datetime.now() + timedelta(days=SESSION_DAYS)).isoformat(timespec="seconds")
    with database() as c:
        c.execute("INSERT INTO sessions(token,user_id,expires_at) VALUES(?,?,?)", (token,user_id,expiry))
    jar = SimpleCookie(); jar["pitwall_session"] = token
    jar["pitwall_session"]["path"] = "/"; jar["pitwall_session"]["httponly"] = True
    jar["pitwall_session"]["samesite"] = "Lax"; jar["pitwall_session"]["max-age"] = SESSION_DAYS*86400
    return jar.output(header="").strip()
