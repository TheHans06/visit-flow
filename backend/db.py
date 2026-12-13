import sqlite3

from flask import current_app, g

from .seed import seed_db

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL, full_name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS entities(
  id TEXT PRIMARY KEY, name TEXT NOT NULL, type TEXT NOT NULL,
  segment TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS activities(
  id INTEGER PRIMARY KEY AUTOINCREMENT, entity_id TEXT NOT NULL,
  entity_name TEXT NOT NULL, entity_type TEXT NOT NULL, region TEXT NOT NULL,
  segment TEXT NOT NULL, visit_date TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'NOT_VISITED', sales_name TEXT NOT NULL);
"""


def get_db():
  if "db" not in g:
    g.db = sqlite3.connect(current_app.config["DB_PATH"])
    g.db.row_factory = sqlite3.Row
  return g.db


def close_db(_=None):
  con = g.pop("db", None)
  if con:
    con.close()


def init_app(app):
  app.teardown_appcontext(close_db)


def init_db():
  con = get_db()
  con.executescript(SCHEMA)
  seed_db(con)
