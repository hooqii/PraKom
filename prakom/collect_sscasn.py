"""Collector untuk endpoint PUBLIK SSCASN (tanpa autentikasi).

Apa yang dilakukan:
  1. GET /portal/api/event  -> cari event "Seleksi CASN Nasional 2026".
  2. GET /portal/api/spf/{event_id} -> daftar formasi (respons ~4 MB gzip / ~45 MB JSON).
  3. Ambil baris BPS, simpan snapshot formasi Prakom Aceh, dan deteksi field baru
     (schema drift). Saat ini API TIDAK memuat jumlah pelamar; jika BKN menambahkan
     field seperti itu (seperti `jumlah_ms` pada portal 2024), kita akan tahu.

Etika: hanya GET ke endpoint yang sama yang dipanggil browser, minimal jeda
MIN_POLL_INTERVAL_HOURS, tanpa paralelisme, tanpa kredensial, tanpa data pribadi.
"""
import gzip
import hashlib
import http.client
import io
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from . import db
from .config import (
    APPLICANT_HINT_PATTERNS, KNOWN_SPF_KEYS, MIN_POLL_INTERVAL_HOURS, RAW,
    SSCASN_EVENT_NAME, SSCASN_EVENTS, SSCASN_HEADERS, SSCASN_SPF, TARGET,
)


def _get(url, timeout=600):
    """GET dengan pembacaan bertahap: jika koneksi diputus server di tengah
    transfer (sering terjadi pada respons ±4 MB ini), data yang sudah diterima
    tetap dipakai dan ditandai tidak lengkap oleh parse_rows()."""
    req = urllib.request.Request(url, headers=SSCASN_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        chunks = []
        try:
            while True:
                c = r.read(65536)
                if not c:
                    break
                chunks.append(c)
        except (ConnectionError, TimeoutError, http.client.IncompleteRead, OSError):
            if not chunks:
                raise
        body = b"".join(chunks)
        if r.headers.get("Content-Encoding") == "gzip":
            try:
                body = gzip.decompress(body)
            except (EOFError, OSError):
                # gzip terpotong: dekompresi sebanyak yang bisa
                body = _partial_gunzip(body)
        return r.status, body


def _partial_gunzip(raw):
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:
        try:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                out.write(chunk)
        except (EOFError, OSError):
            pass
    return out.getvalue()


def parse_rows(text):
    """Parse {"data":[...]} secara streaming agar JSON yang terpotong tetap
    menghasilkan baris-baris utuh. Mengembalikan (rows, complete)."""
    try:
        d = json.loads(text)
        return d.get("data") or [], True
    except ValueError:
        pass
    i = text.find("[")
    if i < 0:
        return [], False
    dec = json.JSONDecoder()
    pos, rows = i + 1, []
    while True:
        while pos < len(text) and text[pos] in " ,\n\r\t":
            pos += 1
        try:
            obj, pos = dec.raw_decode(text, pos)
        except ValueError:
            break
        rows.append(obj)
    return rows, False


def _last_fetch(con):
    r = con.execute(
        "SELECT fetched_at FROM fetch_log WHERE url LIKE '%/portal/api/spf/%' AND complete IS NOT NULL "
        "ORDER BY id DESC LIMIT 1").fetchone()
    return r["fetched_at"] if r else None


def ingest_rows(con, rows, source_url, retrieved_at, complete):
    bps = [r for r in rows if r.get("instansi") == TARGET["institution"]]
    report = {"rows_total": len(rows), "rows_bps": len(bps), "complete": complete,
              "bps_quota_sum": sum(int(r.get("jumlah") or 0) for r in bps)}

    # --- schema drift: field baru di baris mana pun (diperiksa pada semua baris yang terbaca)
    all_keys = set()
    for r in rows:
        all_keys.update(r.keys())
    new_keys = sorted(all_keys - KNOWN_SPF_KEYS)
    report["new_keys"] = new_keys
    if new_keys:
        sample = next((r for r in bps if set(r) & set(new_keys)), rows[0])
        con.execute(
            "INSERT OR IGNORE INTO schema_events (detected_at, source_url, new_keys, sample_json) VALUES (?,?,?,?)",
            (retrieved_at, source_url, json.dumps(new_keys),
             json.dumps({k: sample.get(k) for k in new_keys + ["instansi", "nama_jabatan", "lokasi_formasi"]},
                        ensure_ascii=False)))
        hints = [k for k in new_keys if any(p in k.lower() for p in APPLICANT_HINT_PATTERNS)]
        if hints:
            report["ALERT"] = "Field yang mungkin berisi jumlah pelamar muncul: %s" % hints

    # --- snapshot formasi target
    targets = [r for r in bps
               if r.get("jabatan_kode") == TARGET["jabatan_kode"] and r.get("lokasi_formasi") == TARGET["placement"]]
    report["target_rows"] = []
    for r in targets:
        payload = json.dumps(r, sort_keys=True, ensure_ascii=False)
        extra = {k: r[k] for k in r if k not in KNOWN_SPF_KEYS}
        con.execute(
            "INSERT OR IGNORE INTO formation_snapshots (retrieved_at, source_url, formation_id, event_id, institution,"
            " job_title, formation_type, placement, quota, keys_json, extra_json, payload_sha256)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (retrieved_at, source_url, r["id"], r.get("event_id"), r.get("instansi"), r.get("nama_jabatan"),
             r.get("jenis_formasi"), r.get("lokasi_formasi"), r.get("jumlah"), json.dumps(sorted(r)),
             json.dumps(extra, ensure_ascii=False) if extra else None,
             hashlib.sha256(payload.encode()).hexdigest()))
        report["target_rows"].append({"formation_type": r.get("jenis_formasi"), "quota": r.get("jumlah"),
                                      "extra_fields": extra or None})
    con.commit()

    # arsip baris BPS (bukan seluruh 45 MB) untuk audit
    stamp = retrieved_at.replace(":", "")  # 2026-12-06T120333Z
    (RAW / "sscasn").mkdir(parents=True, exist_ok=True)
    (RAW / "sscasn" / ("spf_bps_%s.json" % stamp)).write_text(json.dumps(bps, ensure_ascii=False, indent=1))
    return report


def collect(con, force=False):
    last = _last_fetch(con)
    if last and not force:
        age = datetime.now(timezone.utc) - datetime.fromisoformat(last.replace("Z", "+00:00"))
        if age < timedelta(hours=MIN_POLL_INTERVAL_HOURS):
            return {"skipped": "fetch terakhir %s (< %d jam). Pakai --force untuk memaksa."
                               % (last, MIN_POLL_INTERVAL_HOURS)}
    now = db.utcnow()
    status, body = _get(SSCASN_EVENTS, timeout=60)
    con.execute("INSERT INTO fetch_log (fetched_at,url,http_status,bytes,complete) VALUES (?,?,?,?,1)",
                (now, SSCASN_EVENTS, status, len(body)))
    events = json.loads(body).get("data") or []
    ev = next((e for e in events if e.get("nama_event") == SSCASN_EVENT_NAME), None)
    if not ev:
        con.commit()
        return {"error": "Event %r tidak ditemukan. Event tersedia: %s"
                         % (SSCASN_EVENT_NAME, [e.get("nama_event") for e in events])}
    url = SSCASN_SPF.format(event_id=ev["event_id"])
    last_err = None
    for attempt in range(2):  # maksimal 2 percobaan, jeda panjang
        try:
            status, body = _get(url)
            break
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            last_err = e
            time.sleep(60)
    else:
        con.execute("INSERT INTO fetch_log (fetched_at,url,http_status,bytes,complete,note) VALUES (?,?,?,?,?,?)",
                    (now, url, None, 0, None, repr(last_err)))
        con.commit()
        return {"error": "Gagal mengambil %s: %r" % (url, last_err)}
    rows, complete = parse_rows(body.decode("utf-8", errors="replace"))
    con.execute("INSERT INTO fetch_log (fetched_at,url,http_status,bytes,complete) VALUES (?,?,?,?,?)",
                (now, url, status, len(body), int(complete)))
    con.commit()
    return ingest_rows(con, rows, url, now, complete)


def ingest_file(con, path, retrieved_at, source_url):
    text = open(path, encoding="utf-8", errors="replace").read()
    if text.lstrip().startswith("["):
        rows, complete = json.loads(text), True
    else:
        rows, complete = parse_rows(text)
    return ingest_rows(con, rows, source_url, retrieved_at, complete)


if __name__ == "__main__":
    con = db.connect()
    print(json.dumps(collect(con, force="--force" in sys.argv), indent=1, ensure_ascii=False))
