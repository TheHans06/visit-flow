from flask import Blueprint, jsonify, request

from ..auth import login_required
from ..db import get_db
from ..utils import SEGMENTS, err

entities_bp = Blueprint("entities", __name__, url_prefix="/api/entities")


def find_entity(entity_id):
    """Cari di master dulu, kalau tidak ada ambil dari riwayat kunjungan."""
    con = get_db()
    row = con.execute("SELECT id,name,type,segment,region FROM entities WHERE id=?", (entity_id,)).fetchone()
    if row:
        return dict(row)
    row = con.execute("SELECT entity_id id,entity_name name,entity_type type,segment,region FROM activities "
                      "WHERE entity_id=? ORDER BY id DESC LIMIT 1", (entity_id,)).fetchone()
    return dict(row) if row else None


@entities_bp.get("")
@login_required
def list_entities():
    segment = request.args.get("segment") or None
    search = (request.args.get("search") or "").strip()
    if segment and segment not in SEGMENTS:
        return err("Segmen harus B2G atau B2B.", 400, {"segment": "Tidak valid"})

    where, params = " WHERE name LIKE ?", [f"%{search}%"]
    if segment:
        where += " AND segment=?"
        params.append(segment)

    con = get_db()
    rows = [dict(r) for r in con.execute(
        f"SELECT id,name,type,segment,region FROM entities{where} ORDER BY name", params)]
    source = "master"
    if not rows:  # fallback: riwayat kunjungan
        source = "history"
        rows = [dict(r) for r in con.execute(
            "SELECT entity_id id,entity_name name,entity_type type,segment,region FROM activities"
            + where.replace("name LIKE", "entity_name LIKE") + " GROUP BY entity_id ORDER BY entity_name", params)]

    seen, data = set(), []
    for r in rows:  # hindari duplikat: kunci = nama + jenis
        key = (r["name"].lower(), r["type"])
        if key not in seen:
            seen.add(key)
            data.append(r)
    return jsonify({"data": data, "source": source})
