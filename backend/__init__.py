import os

from flask import Flask, redirect

from .auth import auth_bp
from .db import init_app, init_db
from .routes import activities_bp, entities_bp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def create_app(db_path=None, secret=None):
    app = Flask(__name__, static_folder=os.path.join(ROOT, "frontend"), static_url_path="")
    app.config["DB_PATH"] = db_path or os.path.join(ROOT, "visitflow.db")
    app.config["SECRET_KEY"] = secret or os.environ.get("SECRET_KEY", "dev-secret-change-me")

    init_app(app)
    for bp in (auth_bp, activities_bp, entities_bp):
        app.register_blueprint(bp)

    @app.get("/")
    def index():
        return redirect("/pages/dashboard.html")

    with app.app_context():
        init_db()
    return app
