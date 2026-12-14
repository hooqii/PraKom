"""Konfigurasi terpusat. Semua nilai di sini berasal dari sumber yang terverifikasi
(lihat docs/LAPORAN_RISET.md) kecuali yang diberi label ASUMSI."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
OUT = ROOT / "out"
DB_PATH = Path(os.environ.get("PRAKOM_DB_PATH", DATA / "prakom.sqlite"))
MODEL_PARAMS = DATA / "model_params.json"

# --- Endpoint publik SSCASN (diverifikasi 2026-12-06 dari bundle frontend
#     https://sscasn.bkn.go.id/_astro/DaftarFormasi.C-AU4ZtS.js) ---
SSCASN_API = "https://api-rekrutmen.bkn.go.id"
SSCASN_EVENTS = SSCASN_API + "/portal/api/event"
SSCASN_SPF = SSCASN_API + "/portal/api/spf/{event_id}"
SSCASN_TAHAPAN = SSCASN_API + "/portal/api/tahapan"  # jadwal per instansi (dipakai halaman beranda SSCASN)
SSCASN_EVENT_NAME = "Seleksi CASN Nasional 2026"
# Header yang sama dengan yang dikirim browser dari halaman resmi (CORS hanya
# mengizinkan origin ini). Tidak ada token/kredensial.
SSCASN_HEADERS = {
    "Origin": "https://sscasn.bkn.go.id",
    "Referer": "https://sscasn.bkn.go.id/",
    "Accept": "application/json",
    "Accept-Encoding": "gzip",
    "User-Agent": "prakom-monitor/0.1 (riset pribadi; polling jarang)",
}
# Frontend resmi meng-cache data 15 menit (ge=9e5 ms), artinya setiap pengunjung mengunduh ulang tiap 15 menit.
# Pemantauan otomatis (GitHub Actions) memakai 1 permintaan per jam: tetap jauh lebih jarang dari satu tab browser.
MIN_POLL_INTERVAL_HOURS = 1
# status.json ditulis ulang tanpa perubahan data paling sering tiap STATUS_REFRESH_HOURS (agar commit/deploy tidak tiap jam).
STATUS_REFRESH_HOURS = 6

# Field yang saat ini dikembalikan /portal/api/spf (2026-12-06). Field baru
# akan dicatat sebagai "schema drift" -- mis. jika BKN menambah jumlah pelamar.
KNOWN_SPF_KEYS = {
    "id", "event_id", "nama_event", "rekrutmen_id", "instansi", "jenis_pengadaan",
    "jenis_formasi", "periode", "jabatan_kode", "nama_jabatan", "group_pendidikan",
    "nama_pendidikan", "lokasi_formasi", "is_disabilitas", "jumlah", "usia_min",
    "usia_max", "jobdesc", "penghasilan_min", "penghasilan_max", "is_butuh_str",
    "persyaratan",
}
APPLICANT_HINT_PATTERNS = ("pelamar", "submit", "_ms", "lulus", "peserta", "pendaftar")

# --- Target formasi (terverifikasi dari API SSCASN & Lampiran B-2/02000/KP.100/2026) ---
TARGET = {
    "institution": "Badan Pusat Statistik",
    "job_title": "Pranata Komputer Ahli Pertama",
    "jabatan_kode": "JF0010504",
    "placement": "Provinsi Aceh",
}
QUOTA = {"UMUM": 11, "PENYANDANG DISABILITAS": 1}  # total 12
SKB_MULTIPLIER = 3  # Pengumuman BPS B-2/02000/KP.100/2026 bag. VIII.3
BPS_TOTAL_QUOTA = 7285
NATIONAL_CPNS_QUOTA = 154052  # dikutip media dari KemenPANRB; belum diverifikasi ke dokumen primer

# --- Jadwal resmi (Pengumuman BPS, Tabel 4) ---
SCHEDULE = [
    ("2026-11-27", "2026-12-21", "Pendaftaran SSCASN"),
    ("2027-01-05", "2027-01-08", "Pengumuman hasil seleksi administrasi"),
    ("2027-01-14", "2027-01-16", "Pengumuman pasca sanggah administrasi"),
    ("2027-01-27", "2027-02-01", "Pengumuman daftar peserta SKD"),
    ("2027-02-02", "2027-02-21", "Pelaksanaan SKD"),
    ("2027-03-01", "2027-03-07", "Pengumuman hasil SKD"),
    ("2027-03-30", "2027-04-06", "Pelaksanaan SKB CAT"),
    ("2027-04-15", "2027-04-20", "Pengumuman hasil akhir"),
]

PERSONAL = {"target_skd": 450, "best_tryout": 405}

DATA_STATUSES = (
    "verified_official",       # dokumen/API resmi, angka spesifik formasi
    "official_aggregate",      # angka resmi tetapi agregat (mis. seluruh BPS)
    "independently_reported",  # media yang mengutip BKN/BPS
    "community_reported",      # OSINT / komunitas
    "statistical_estimate",    # keluaran model
)
CONFIDENCE = ("high", "medium", "low")
