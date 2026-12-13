# Visit Flow

Prototype aplikasi untuk mencatat dan memantau kunjungan tim lapangan (semua data dan nama fiktif). Backend Flask + SQLite, frontend HTML/CSS/JavaScript murni (ES modules) yang disajikan oleh Flask, jadi cukup satu perintah untuk menjalankannya.

## Struktur
```
visit-flow/
├── backend/
│   ├── __init__.py      # create_app (app factory)
│   ├── auth.py          # login + decorator login_required
│   ├── routes/          # path API: activities.py, entities.py
│   ├── db.py            # koneksi + schema SQLite
│   ├── seed.py          # data seed fiktif + akun demo
│   ├── utils.py         # konstanta, helper validasi, serializer
│   └── tests/           # pengujian API
├── frontend/
│   ├── pages/           # login.html, dashboard.html
│   ├── components/      # header, filter-bar, add-form, activity-table
│   ├── css/
│   └── js/              # api.js, login.js, dashboard.js, utils.js
├── run.py               # entry point
└── requirements.txt
```

## Cara menjalankan
```bash
pip install -r requirements.txt
python run.py                      
```
buka http://localhost:5000

Database visitflow.db dibuat otomatis di folder root + diisi data seed saat pertama kali jalan (hapus file untuk reset).

Frontend dan backend berjalan dalam satu server: Flask menyajikan file di frontend/ dan endpoint API di /api/....

## Tes:

python -m pytest backend/tests -q

## Akun demo
| Username | Password | Nama Sales |
|----------|----------|------------|
| rina     | rina123  | Rina Sales |
| budi     | budi123  | Budi Sales |

## Fitur
Daftar rencana kunjungan: entitas, segmen, wilayah, tanggal, status, dan nama Sales.
Pencarian nama entitas + filter segmen, status, tanggal mulai/akhir (bisa digabung, tanggal inklusif), dijalankan di backend.
Loading, pesan error (dengan tombol coba lagi), dan empty state.
Tambah rencana kunjungan dengan validasi per field.
Tandai kunjungan VISITED / NOT_VISITED, disimpan lewat backend dan langsung terlihat di frontend.
Login berbasis token; semua endpoint API dilindungi. Nama Sales diambil dari token login (bukan dari input klien), jadi tidak bisa dipalsukan.

## Keputusan teknis
- **Flask + SQLite**: ringan, cukup untuk beberapa endpoint, dan stack yang saya kuasai. Dipecah dengan Blueprint (routes/, auth.py) agar tiap file punya satu tanggung jawab.
- **Vanilla JS + ES modules**: kebutuhan UI kecil, tanpa build step sehingga reviewer cukup menjalankan satu perintah. Komponen dipisah per fungsi di
- **Auth**: token bertanda tangan (itsdangerous, bawaan Flask) dikirim via header Authorization: Bearer, kedaluwarsa 8 jam. Password di-hash (werkzeug).
- Ringkasan dihitung dari baris hasil query yang sama dengan daftar, sehingga selalu konsisten.
- Entitas: master data dulu, fallback ke riwayat kunjungan bila kosong; duplikat dibuang (kunci nama + jenis), jenis ditampilkan di dropdown.
- Segmen rencana harus sama dengan segmen entitas (422 bila tidak).

## API
`POST /api/auth/login` · `GET /api/activities?segment&status&from&to&search` · `POST /api/activities` · `PATCH /api/activities/:id` · `GET /api/entities?segment&search`

## Batasan yang diketahui
- SQLite lokal, bukan untuk produksi; `SECRET_KEY` default hanya untuk dev (set lewat env).
- Semua user melihat semua kunjungan (belum ada role), tanpa pagination dan rate limiting.
- Token tidak bisa dicabut dari server (hanya kedaluwarsa); tidak ada edit/hapus rencana; tidak ada tes frontend.

## Penggunaan AI
Saya memakai Claude (AI) untuk membantu membuat kerangka awal proyek.

AI (Claude) dipakai untuk menyusun kerangka awal. Perkiraan: **~40%** kode. Modules yang dibantu AI: /backend/seed.py
    /backend/auth.py
    /backend/db.py
    /frontend/js/login.js
    /frontend/css/style.css
    /frontned/components/add-form.js (line 5 - 17)
    README.MD untuk mempercepat dokumentasi
