"""Lapisan database SQLite. Field yang tidak diketahui disimpan sebagai NULL --
tidak pernah diisi angka buatan."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone

from .config import DB_PATH, DATA_STATUSES, CONFIDENCE

SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
    id                        INTEGER PRIMARY KEY,
    timestamp                 TEXT NOT NULL,   -- waktu data (as-of), ISO-8601 UTC
    retrieved_at              TEXT NOT NULL,   -- waktu kita mengambil data, ISO-8601 UTC
    source_url                TEXT NOT NULL,
    source_name               TEXT NOT NULL,
    scope                     TEXT NOT NULL,   -- PRAKOM_ACEH_UMUM | PRAKOM_ACEH_DISABILITAS | PRAKOM_ACEH_ALL | BPS_ALL | NASIONAL
    institution               TEXT,
    job_title                 TEXT,
    placement                 TEXT,
    formation_type            TEXT,
    quota                     INTEGER,
    applicant_count           INTEGER,         -- sudah memilih formasi
    submitted_count           INTEGER,         -- sudah submit/selesai
    administrative_pass_count INTEGER,
    skd_attendance_count      INTEGER,
    skd_pass_count            INTEGER,         -- memenuhi nilai ambang batas (P/L + P)
    skb_count                 INTEGER,         -- kode P/L (berhak ikut SKB)
    data_status               TEXT NOT NULL CHECK (data_status IN ({statuses})),
    confidence_level          TEXT NOT NULL CHECK (confidence_level IN ({conf})),
    notes                     TEXT,
    record_hash               TEXT NOT NULL UNIQUE
);
CREATE INDEX IF NOT EXISTS ix_obs_scope_ts ON observations(scope, timestamp);

CREATE TABLE IF NOT EXISTS formation_snapshots (
    id             INTEGER PRIMARY KEY,
    retrieved_at   TEXT NOT NULL,
    source_url     TEXT NOT NULL,
    formation_id   TEXT NOT NULL,
    event_id       TEXT,
    institution    TEXT,
    job_title      TEXT,
    formation_type TEXT,
    placement      TEXT,
    quota          INTEGER,
    keys_json      TEXT,           -- daftar field yang dikembalikan API
    extra_json     TEXT,           -- nilai field yang TIDAK dikenal (schema drift)
    payload_sha256 TEXT NOT NULL,
    UNIQUE(formation_id, payload_sha256)
);

CREATE TABLE IF NOT EXISTS schema_events (
    id          INTEGER PRIMARY KEY,
    detected_at TEXT NOT NULL,
    source_url  TEXT NOT NULL,
    new_keys    TEXT NOT NULL,
    sample_json TEXT,
    UNIQUE(source_url, new_keys)
);

CREATE TABLE IF NOT EXISTS fetch_log (
    id          INTEGER PRIMARY KEY,
    fetched_at  TEXT NOT NULL,
    url         TEXT NOT NULL,
    http_status INTEGER,
    bytes       INTEGER,
    complete    INTEGER,           -- 1 jika JSON utuh, 0 jika terpotong
    note        TEXT
);

CREATE TABLE IF NOT EXISTS estimates (
    id        INTEGER PRIMARY KEY,
    run_at    TEXT NOT NULL,
    as_of     TEXT NOT NULL,       -- observasi terbaru yang dipakai
    metric    TEXT NOT NULL,
    p10       REAL, p50 REAL, p90 REAL,
    params_json TEXT NOT NULL
);
""".format(
    statuses=",".join("'%s'" % s for s in DATA_STATUSES),
    conf=",".join("'%s'" % c for c in CONFIDENCE),
)

OBS_FIELDS = (
    "timestamp", "source_url", "source_name", "scope", "institution", "job_title",
    "placement", "formation_type", "quota", "applicant_count", "submitted_count",
    "administrative_pass_count", "skd_attendance_count", "skd_pass_count", "skb_count",
    "data_status", "confidence_level", "notes",
)
COUNT_FIELDS = (
    "applicant_count", "submitted_count", "administrative_pass_count",
    "skd_attendance_count", "skd_pass_count", "skb_count",
)


def utcnow():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def connect(path=DB_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def _hash(rec):
    # Duplikat = sumber, cakupan, waktu data, dan semua angka identik.
    key = [rec.get(k) for k in ("timestamp", "source_url", "scope", "formation_type") + COUNT_FIELDS]
    return hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()


def insert_observation(con, rec):
    """Masukkan satu observasi. Mengembalikan (inserted: bool, record_hash)."""
    rec = {k: rec.get(k) for k in OBS_FIELDS}
    for k in COUNT_FIELDS + ("quota",):
        if rec[k] in ("", None):
            rec[k] = None
        else:
            rec[k] = int(str(rec[k]).replace(".", "").replace(",", ""))
    for k in ("institution", "job_title", "placement", "formation_type", "notes"):
        if rec[k] == "":
            rec[k] = None
    if rec["data_status"] not in DATA_STATUSES:
        raise ValueError("data_status tidak valid: %r" % rec["data_status"])
    if rec["confidence_level"] not in CONFIDENCE:
        raise ValueError("confidence_level tidak valid: %r" % rec["confidence_level"])
    h = _hash(rec)
    cur = con.execute(
        "INSERT OR IGNORE INTO observations (%s, retrieved_at, record_hash) VALUES (%s)"
        % (", ".join(OBS_FIELDS), ", ".join("?" * (len(OBS_FIELDS) + 2))),
        [rec[k] for k in OBS_FIELDS] + [utcnow(), h],
    )
    con.commit()
    return cur.rowcount == 1, h


def observations(con, scope=None):
    q = "SELECT * FROM observations"
    args = []
    if scope:
        q += " WHERE scope = ?"
        args.append(scope)
    q += " ORDER BY timestamp, id"
    return [dict(r) for r in con.execute(q, args)]
