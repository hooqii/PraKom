#!/usr/bin/env python3
"""CLI Prakom BPS Aceh Applicant Intelligence.

  python3 run.py init                 # buat DB + muat data/seed_observations.csv + snapshot formasi
  python3 run.py collect [--force]    # ambil API publik SSCASN (maks 1x / 6 jam), cek schema drift
  python3 run.py add                  # tambah observasi manual (interaktif) — mis. rekap BKN harian
  python3 run.py parse-pdf FILE       # hitung peserta Prakom Aceh dari PDF pengumuman BPS (tanpa simpan nama)
  python3 run.py add-official FILE    # parse-pdf + konfirmasi manual -> simpan sebagai verified_official
  python3 run.py validate             # cek konsistensi & konflik antarsumber
  python3 run.py estimate             # jalankan model (data/model_params.json)
  python3 run.py dashboard            # bangun out/dashboard.html
  python3 run.py all                  # collect (jika boleh) + validate + dashboard
  python3 run.py skb                  # validasi bank soal + bangun out/belajar.html & out/tryout.html
  python3 run.py serve [PORT]         # server lokal http://127.0.0.1:8765 — hasil tryout tersinkron ke dashboard
"""
import csv
import glob
import json
import sys

from prakom import db
from prakom.config import DATA, DATA_STATUSES, CONFIDENCE, RAW, TARGET


def cmd_init():
    con = db.connect()
    n = 0
    with open(DATA / "seed_observations.csv", encoding="utf-8") as f:
        for rec in csv.DictReader(f):
            ok, _ = db.insert_observation(con, rec)
            n += ok
    print("observasi baru: %d" % n)
    from prakom.collect_sscasn import ingest_rows
    for path in sorted(glob.glob(str(RAW / "sscasn" / "spf_bps_*.json")))[:1]:
        stamp = path.rsplit("_", 1)[-1].replace(".json", "")  # 2026-12-06T120333Z
        ts = "%s:%s:%sZ" % (stamp[:13], stamp[13:15], stamp[15:17])
        rows = json.load(open(path, encoding="utf-8"))
        rep = ingest_rows(con, rows, "https://api-rekrutmen.bkn.go.id/portal/api/spf/01a1f6d0-b9de-7098-8ffc-ea929f5ad285",
                          ts, True)
        print("snapshot %s: %d baris BPS, kuota %d, target %s" % (ts, rep["rows_bps"], rep["bps_quota_sum"], rep["target_rows"]))


def _ask(prompt, choices=None, default=None):
    while True:
        v = input("%s%s%s: " % (prompt, " %s" % list(choices) if choices else "", " [%s]" % default if default else "")).strip()
        v = v or default or ""
        if not choices or v in choices:
            return v
        print("  pilih salah satu dari", choices)


def cmd_add():
    con = db.connect()
    print("Kosongkan field yang tidak diketahui (akan disimpan NULL). Waktu dalam UTC ISO-8601, mis. 2026-12-08T04:00:00Z")
    rec = {
        "timestamp": _ask("timestamp (waktu data)"),
        "source_url": _ask("source_url"),
        "source_name": _ask("source_name"),
        "scope": _ask("scope", ("PRAKOM_ACEH_UMUM", "PRAKOM_ACEH_DISABILITAS", "BPS_ALL", "NASIONAL")),
    }
    if rec["scope"].startswith("PRAKOM"):
        rec.update(institution=TARGET["institution"], job_title=TARGET["job_title"], placement=TARGET["placement"],
                   formation_type="UMUM" if rec["scope"].endswith("UMUM") else "PENYANDANG DISABILITAS")
    for k in db.COUNT_FIELDS:
        rec[k] = _ask(k)
    rec["data_status"] = _ask("data_status", DATA_STATUSES)
    rec["confidence_level"] = _ask("confidence_level", CONFIDENCE)
    rec["notes"] = _ask("notes")
    ok, h = db.insert_observation(con, rec)
    print("tersimpan" if ok else "DUPLIKAT — tidak disimpan", h[:12])


def cmd_parse_pdf(path, confirm=False):
    from prakom.parse_bps_pdf import count
    res = count(path)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    if not res:
        print("Tidak ada bagian Prakom + Aceh terdeteksi. Periksa format PDF secara manual.")
    if confirm and res:
        con = db.connect()
        for r in res:
            print("\n== %s | %s | %s" % (r["job_title"], r["placement"], r["formation_type"]))
            kind = _ask("Jenis PDF", ("admin", "skd", "skip"), "skip")
            if kind == "skip":
                continue
            ft = "UMUM" if (r["formation_type"] or "").startswith("UMUM") else "PENYANDANG DISABILITAS"
            rec = {"timestamp": _ask("tanggal pengumuman (UTC ISO)"), "source_url": _ask("URL resmi PDF"),
                   "source_name": _ask("nama/nomor pengumuman"),
                   "scope": "PRAKOM_ACEH_UMUM" if ft == "UMUM" else "PRAKOM_ACEH_DISABILITAS",
                   "institution": TARGET["institution"], "job_title": TARGET["job_title"],
                   "placement": TARGET["placement"], "formation_type": ft,
                   "data_status": "verified_official", "confidence_level": "high",
                   "notes": "parse_bps_pdf: %s; dicek manual" % json.dumps(r["codes"])}
            if kind == "admin":
                rec["administrative_pass_count"] = r["rows_listed"]
            else:
                rec.update(skd_attendance_count=r["skd_attendance_count"], skd_pass_count=r["skd_pass_count"],
                           skb_count=r["skb_count"])
            print("Akan disimpan:", {k: v for k, v in rec.items() if k.endswith("count")})
            if _ask("Sudah dicocokkan manual dengan PDF? (y/n)", ("y", "n"), "n") == "y":
                print(db.insert_observation(con, rec))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return
    c = argv[1]
    if c == "init":
        cmd_init()
    elif c == "collect":
        from prakom.collect_sscasn import collect
        print(json.dumps(collect(db.connect(), force="--force" in argv), indent=1, ensure_ascii=False))
    elif c == "add":
        cmd_add()
    elif c == "parse-pdf":
        cmd_parse_pdf(argv[2])
    elif c == "add-official":
        cmd_parse_pdf(argv[2], confirm=True)
    elif c == "validate":
        from prakom.validate import check
        for lvl, scope, msg in check(db.connect()):
            print("[%s] %s: %s" % (lvl, scope, msg))
    elif c == "estimate":
        from prakom.estimate import run
        print(json.dumps(run(db.connect()), indent=1, ensure_ascii=False))
    elif c == "dashboard":
        from prakom.dashboard import build
        from prakom.skb_pages import build as build_skb
        print(build())
        print(*build_skb()[0], sep="\n")
    elif c == "skb":
        from prakom.skb_pages import build as build_skb
        files, per = build_skb()
        print("bank soal per modul:", per)
        print(*files, sep="\n")
    elif c == "serve":
        from prakom.dashboard import build
        from prakom.skb_pages import build as build_skb
        from prakom.skb import serve
        build(); build_skb()
        serve(int(argv[2]) if len(argv) > 2 else 8765)
    elif c == "all":
        from prakom.collect_sscasn import collect
        from prakom.dashboard import build
        from prakom.skb_pages import build as build_skb
        print(json.dumps(collect(db.connect()), ensure_ascii=False))
        print(build())
        print(*build_skb()[0], sep="\n")
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
