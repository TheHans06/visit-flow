from datetime import date

from flask import jsonify

SEGMENTS = {"B2G", "B2B"}
STATUSES = {"NOT_VISITED", "VISITED"}


def err(msg, code, fields=None):
    return jsonify({"error": msg, "fields": fields or {}}), code


def parse_date(v):
    try:
        return date.fromisoformat(v).isoformat() if v and len(v) == 10 else None
    except ValueError:
        return None


def activity_json(r):
    return {"id": r["id"], "entityId": r["entity_id"], "entityName": r["entity_name"],
        "entityType": r["entity_type"], "region": r["region"], "segment": r["segment"],
        "visitDate": r["visit_date"], "status": r["status"], "salesName": r["sales_name"]}
