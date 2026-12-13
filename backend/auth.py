from functools import wraps

from flask import Blueprint, current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash

from .db import get_db
from .utils import err

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
TOKEN_TTL = 8 * 3600  # 8 jam


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return err("Silakan login terlebih dahulu.", 401)
        try:
            g.user = _serializer().loads(header[7:], max_age=TOKEN_TTL)
        except (BadSignature, SignatureExpired):
            return err("Sesi tidak valid atau sudah habis. Silakan login ulang.", 401)
        return f(*args, **kwargs)
    return wrapper


@auth_bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    row = get_db().execute("SELECT * FROM users WHERE username=?", (str(body.get("username", "")),)).fetchone()
    if not row or not check_password_hash(row["password_hash"], str(body.get("password", ""))):
        return err("Username atau password salah.", 401)
    token = _serializer().dumps({"id": row["id"], "name": row["full_name"]})
    return jsonify({"token": token, "user": {"username": row["username"], "name": row["full_name"]}})
