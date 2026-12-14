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
import glob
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
    APPLICANT_HINT_PATTERNS, KNOWN_SPF_KEYS, MIN_POLL_INTERVAL_HOURS, RAW, STATUS_REFRESH_HOURS,
    SSCASN_EVENT_NAME, SSCASN_EVENTS, SSCASN_HEADERS, SSCASN_SPF, SSCASN_TAHAPAN, TARGET,
)

ARCHIVE = RAW / "sscasn"
STATUS_FILE = ARCHIVE / "status.json"


def _stamp(ts):
    return ts.replace(":", "")  # 2026-12-06T12:03:33Z -> 2026-12-06T120333Z


def stamp_to_iso(stamp):
    return "%s:%s:%sZ" % (stamp[:13], stamp[13:15], stamp[15:17])


def latest_file(prefix):
    files = sorted(glob.glob(str(ARCHIVE / (prefix + "_*.json"))))
    return files[-1] if files else None


def _canon(obj):
    if isinstance(obj, list):
        obj = sorted(obj, key=lambda r: str(r.get("id")) if isinstance(r, dict) else str(r))
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _archive_if_changed(prefix, obj, retrieved_at):
    """Simpan arsip hanya bila isinya berbeda dari arsip terakhir. Kembalikan (changed, path)."""
    last = latest_file(prefix)
    if last and _canon(json.load(open(last, encoding="utf-8"))) == _canon(obj):
        return False, last
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    path = ARCHIVE / ("%s_%s.json" % (prefix, _stamp(retrieved_at)))
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1))
    return True, str(path)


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


def ingest_rows(con, rows, source_url, retrieved_at, complete, archive=True):
    bps = [r for r in rows if r.get("instansi") == TARGET["institution"]]
    report = {"rows_total": len(rows), "rows_bps": len(bps), "complete": complete,
              "bps_quota_sum": sum(int(r.get("jumlah") or 0) for r in bps),
              "quota_total": sum(int(r.get("jumlah") or 0) for r in rows) if complete else None}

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

    # arsip baris BPS (bukan seluruh 45 MB) untuk audit, hanya bila lengkap dan berubah
    report["changed"] = False
    if archive and complete:
        report["changed"], report["archive"] = _archive_if_changed("spf_bps", bps, retrieved_at)
    return report


def collect_tahapan(retrieved_at):
    """Jadwal resmi BPS (CPNS, event nasional) dari endpoint publik /portal/api/tahapan."""
    status, body = _get(SSCASN_TAHAPAN, timeout=120)
    data = json.loads(body).get("data") or []
    ent = next((e for e in data if (e.get("event_nama") or "").strip() == SSCASN_EVENT_NAME
                and e.get("rekrutmen_instansi_nama") == TARGET["institution"]
                and e.get("jenis_pengadaan_nama") == "CPNS"), None)
    if not ent:
        return {"error": "tahapan BPS tidak ditemukan"}
    stages = [{k: t.get(k) for k in ("urutan", "nama", "tanggal_mulai", "tanggal_akhir", "tanggal_final", "link")}
              for t in ent.get("rekrutmen_tahapan") or []]
    changed, path = _archive_if_changed("tahapan_bps", stages, retrieved_at)
    return {"changed": changed, "archive": path, "n_stages": len(stages)}


def load_tahapan():
    p = latest_file("tahapan_bps")
    return (json.load(open(p, encoding="utf-8")), p.rsplit("_", 1)[-1][:-5]) if p else (None, None)


def load_status():
    return json.loads(STATUS_FILE.read_text(encoding="utf-8")) if STATUS_FILE.exists() else {}


def _target_from_archive(path):
    if not path:
        return None
    rows = json.load(open(path, encoding="utf-8"))
    return sorted([[r.get("jenis_formasi"), r.get("jumlah")] for r in rows
                   if r.get("jabatan_kode") == TARGET["jabatan_kode"] and r.get("lokasi_formasi") == TARGET["placement"]])


def _stage_dates(stages):
    return {s["nama"]: [s["tanggal_mulai"], s["tanggal_akhir"]] for s in stages or [] if s.get("nama")}


def update_status(spf_report, tah_report, prev_spf, prev_tah, now):
    """Tulis status.json bila ada perubahan atau status terakhir sudah > STATUS_REFRESH_HOURS.
    Kembalikan (status, written, events) — events = hal penting yang baru terjadi (untuk notifikasi)."""
    prev = load_status()
    ok = "error" not in spf_report and "skipped" not in spf_report and spf_report.get("complete", False)
    changed = bool(spf_report.get("changed") or tah_report.get("changed"))
    events = []
    if spf_report.get("ALERT") and spf_report.get("new_keys") != prev.get("new_keys"):
        events.append(spf_report["ALERT"])
    elif spf_report.get("new_keys") and spf_report.get("new_keys") != prev.get("new_keys"):
        events.append("Field baru di API formasi: %s" % ", ".join(spf_report["new_keys"]))
    if spf_report.get("changed"):
        before, after = _target_from_archive(prev_spf), _target_from_archive(latest_file("spf_bps"))
        if before is not None and before != after:
            events.append("Kuota Prakom Aceh berubah: %s -> %s" % (before, after))
    if tah_report.get("changed") and prev_tah:
        old = _stage_dates(json.load(open(prev_tah, encoding="utf-8")))
        new = _stage_dates(load_tahapan()[0])
        diff = ["%s: %s -> %s" % (k, old.get(k), v) for k, v in new.items() if old.get(k) != v]
        if diff:
            events.append("Jadwal BPS berubah: " + "; ".join(diff[:5]))
    status = {
        "last_check": now, "ok": ok, "error": spf_report.get("error") or tah_report.get("error"),
        "last_change": now if changed else prev.get("last_change"),
        "rows_total": spf_report.get("rows_total"), "rows_bps": spf_report.get("rows_bps"),
        "bps_quota_sum": spf_report.get("bps_quota_sum"), "target_rows": spf_report.get("target_rows"),
        "quota_total": spf_report.get("quota_total") or prev.get("quota_total"),
        "new_keys": spf_report.get("new_keys") or [], "events": events or prev.get("events") or [],
        "events_at": now if events else prev.get("events_at"),
        "spf_file": (latest_file("spf_bps") or "").rsplit("/", 1)[-1],
        "tahapan_file": (latest_file("tahapan_bps") or "").rsplit("/", 1)[-1],
        "interval": "tiap jam (GitHub Actions)",
    }
    age_h = None
    if prev.get("last_check"):
        age_h = (datetime.fromisoformat(now.replace("Z", "+00:00"))
                 - datetime.fromisoformat(prev["last_check"].replace("Z", "+00:00"))).total_seconds() / 3600
    write = (changed or bool(events) or prev.get("ok") != ok or age_h is None or age_h >= STATUS_REFRESH_HOURS
             or status["quota_total"] != prev.get("quota_total"))
    if write:
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        STATUS_FILE.write_text(json.dumps(status, ensure_ascii=False, indent=1) + "\n")
    return status, write, events


def autoupdate(con):
    """Satu putaran pemantauan: formasi + jadwal + status. Dipanggil `run.py autoupdate` (GitHub Actions)."""
    now = db.utcnow()
    prev_spf, prev_tah = latest_file("spf_bps"), latest_file("tahapan_bps")
    try:
        spf = collect(con, force=True)
    except Exception as e:  # jaringan/HTTP: dicatat di status, bukan crash
        spf = {"error": repr(e)}
    try:
        tah = collect_tahapan(now)
    except Exception as e:
        tah = {"error": repr(e)}
    status, written, events = update_status(spf, tah, prev_spf, prev_tah, now)
    return {"spf": spf, "tahapan": tah, "status_written": written, "events": events, "status": status}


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
