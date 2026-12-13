from werkzeug.security import generate_password_hash

ENTITIES = [
    ("ent-001", "Kantor Layanan Melati", "Instansi", "B2G", "Bandung"),
    ("ent-002", "Toko Sinar Jaya", "Perusahaan", "B2B", "Jakarta"),
    ("ent-003", "Dinas Pendidikan Kota Anggrek", "Instansi", "B2G", "Bandung"),
    ("ent-004", "Puskesmas Kenanga", "Instansi", "B2G", "Cimahi"),
    ("ent-005", "PT Mawar Logistik", "Perusahaan", "B2B", "Bekasi"),
    ("ent-006", "Melati Boga", "Perusahaan", "B2B", "Bandung"),
    ("ent-007", "Kantor Layanan Melati", "Perusahaan", "B2B", "Jakarta"),
    ("ent-008", "Koperasi Dahlia", "Koperasi", "B2B", "Bogor"),
]

ACTIVITIES = [
    ("ent-001", "Kantor Layanan Melati", "Instansi", "Bandung", "B2G", "2026-03-01", "VISITED", "Rina Sales"),
    ("ent-002", "Toko Sinar Jaya", "Perusahaan", "Jakarta", "B2B", "2026-03-10", "NOT_VISITED", "Budi Sales"),
    ("ent-003", "Dinas Pendidikan Kota Anggrek", "Instansi", "Bandung", "B2G", "2026-03-15", "VISITED", "Rina Sales"),
    ("ent-004", "Puskesmas Kenanga", "Instansi", "Cimahi", "B2G", "2026-03-31", "NOT_VISITED", "Budi Sales"),
    ("ent-005", "PT Mawar Logistik", "Perusahaan", "Bekasi", "B2B", "2026-04-02", "NOT_VISITED", "Rina Sales"),
    ("ent-006", "Melati Boga", "Perusahaan", "Bandung", "B2B", "2026-12-14", "NOT_VISITED", "Budi Sales"),
    ("hist-001", "Balai Desa Teratai", "Instansi", "Garut", "B2G", "2026-02-20", "VISITED", "Rina Sales"),
]
USERS = [("rina", "rina123", "Rina Sales"), ("budi", "budi123", "Budi Sales")]


def seed_db(con):
    if con.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        return
    con.executemany("INSERT INTO users(username,password_hash,full_name) VALUES(?,?,?)",
                    [(u, generate_password_hash(p), n) for u, p, n in USERS])
    con.executemany("INSERT INTO entities VALUES(?,?,?,?,?)", ENTITIES)
    con.executemany(
        "INSERT INTO activities(entity_id,entity_name,entity_type,region,segment,visit_date,status,sales_name)"
        " VALUES(?,?,?,?,?,?,?,?)", ACTIVITIES)
    con.commit()
