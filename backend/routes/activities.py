from flask import Blueprint, g, jsonify, request

from ..auth import login_required
from ..db import get_db
from ..utils import SEGMENTS, STATUSES, activity_json, err, parse_date
from .entities import find_entity

activities_bp = Blueprint("activities", __name__, url_prefix="/api/activities")


@activities_bp.get("")
@login_required
def list_activities():
    a = request.args
    segment, status = a.get("segment") or None, a.get("status") or None
    frm, to, search = a.get("from") or None, a.get("to") or None, (a.get("search") or "").strip()
    if segment and segment not in SEGMENTS:
        return err("Segmen harus B2G atau B2B.", 400, {"segment": "Tidak valid"})
    if status and status not in STATUSES:
        return err("Status harus NOT_VISITED atau VISITED.", 400, {"status": "Tidak valid"})
    if frm and not parse_date(frm):
        return err("Format tanggal mulai harus YYYY-MM-DD.", 400, {"from": "Tidak valid"})
    if to and not parse_date(to):
        return err("Format tanggal akhir harus YYYY-MM-DD.", 400, {"to": "Tidak valid"})
    if frm and to and frm > to:
        return err("Tanggal mulai tidak boleh setelah tanggal akhir.", 400, {"from": "Lebih besar dari tanggal akhir"})

    query, params = "SELECT * FROM activities WHERE 1=1", []
    for cond, val in (("segment=?", segment), ("status=?", status), ("visit_date>=?", frm), ("visit_date<=?", to)):
        if val:
            query += " AND " + cond
            params.append(val)
    if search:
        query += " AND entity_name LIKE ?"
        params.append(f"%{search}%")

    rows = get_db().execute(query + " ORDER BY visit_date, id", params).fetchall()
    data = [activity_json(r) for r in rows]
    # ringkasan dihitung dari baris yang sama dengan daftar -> selalu konsisten
    summary = {"total": len(data),
               "VISITED": sum(d["status"] == "VISITED" for d in data),
               "NOT_VISITED": sum(d["status"] == "NOT_VISITED" for d in data)}
    return jsonify({"data": data, "summary": summary})


@activities_bp.post("")
@login_required
def create_activity():
    body = request.get_json(silent=True) or {}
    entity_id = str(body.get("entityId") or "").strip()
    segment, visit_date = body.get("segment"), str(body.get("visitDate") or "").strip()
    entity = find_entity(entity_id) if entity_id else None

    fields = {}
    if not entity_id:
        fields["entityId"] = "Entitas wajib dipilih."
    elif not entity:
        fields["entityId"] = "Entitas tidak ditemukan."
    if not segment:
        fields["segment"] = "Segmen wajib dipilih."
    elif segment not in SEGMENTS:
        fields["segment"] = "Segmen harus B2G atau B2B."
    elif entity and entity["segment"] != segment:
        fields["segment"] = f"Segmen tidak sesuai. Entitas ini termasuk {entity['segment']}."
    if not visit_date:
        fields["visitDate"] = "Tanggal kunjungan wajib diisi."
    elif not parse_date(visit_date):
        fields["visitDate"] = "Format tanggal harus YYYY-MM-DD."
    if fields:
        return err("Data belum valid, periksa kembali isian Anda.", 422, fields)

    con = get_db()
    cur = con.execute(
        "INSERT INTO activities(entity_id,entity_name,entity_type,region,segment,visit_date,status,sales_name)"
        " VALUES(?,?,?,?,?,?,'NOT_VISITED',?)",
        (entity["id"], entity["name"], entity["type"], entity["region"], segment, visit_date, g.user["name"]))
    con.commit()
    row = con.execute("SELECT * FROM activities WHERE id=?", (cur.lastrowid,)).fetchone()
    return jsonify(activity_json(row)), 201


@activities_bp.patch("/<int:activity_id>")
@login_required
def update_activity(activity_id):
    status = (request.get_json(silent=True) or {}).get("status")
    if status not in STATUSES:
        return err("Status harus NOT_VISITED atau VISITED.", 422, {"status": "Tidak valid"})
    con = get_db()
    if not con.execute("SELECT 1 FROM activities WHERE id=?", (activity_id,)).fetchone():
        return err("Aktivitas tidak ditemukan.", 404)
    con.execute("UPDATE activities SET status=? WHERE id=?", (status, activity_id))
    con.commit()
    row = con.execute("SELECT * FROM activities WHERE id=?", (activity_id,)).fetchone()
    return jsonify(activity_json(row))
