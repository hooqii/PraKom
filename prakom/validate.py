"""Validasi data: konsistensi funnel, monotonisitas, duplikasi, perbandingan
silang sumber, dan deteksi anomali. Tidak pernah 'memilih' angka: perbedaan
antarsumber ditampilkan apa adanya."""
from collections import defaultdict
from datetime import datetime

from . import db
from .config import QUOTA, SKB_MULTIPLIER

FUNNEL = ("applicant_count", "submitted_count", "administrative_pass_count",
          "skd_attendance_count", "skd_pass_count", "skb_count")
CREDIBILITY = {"verified_official": 1.0, "official_aggregate": 0.9, "independently_reported": 0.7,
               "community_reported": 0.4, "statistical_estimate": 0.2}


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def check(con):
    issues = []  # (level, scope, message)
    obs = db.observations(con)
    by_scope = defaultdict(list)
    for o in obs:
        by_scope[o["scope"]].append(o)

    for o in obs:
        if o["data_status"] == "statistical_estimate":
            continue
        # 1. konsistensi funnel: tiap tahap <= tahap sebelumnya
        vals = [(f, o[f]) for f in FUNNEL if o[f] is not None]
        for (fa, a), (fb, b) in zip(vals, vals[1:]):
            if b > a:
                issues.append(("ERROR", o["scope"], "#%d %s (%d) > %s (%d) — %s"
                               % (o["id"], fb, b, fa, a, o["source_name"])))
        # 2. batas SKB = 3 x kebutuhan
        if o["skb_count"] is not None and o["formation_type"] in QUOTA:
            cap = SKB_MULTIPLIER * QUOTA[o["formation_type"]]
            if o["skb_count"] > cap:
                issues.append(("ERROR", o["scope"], "#%d skb_count %d > %d (3 x kebutuhan)" % (o["id"], o["skb_count"], cap)))
        # 3. timestamp tidak di masa depan relatif terhadap waktu ambil
        if _ts(o["timestamp"]) > _ts(o["retrieved_at"]):
            issues.append(("WARN", o["scope"], "#%d timestamp data (%s) setelah waktu ambil (%s)"
                           % (o["id"], o["timestamp"], o["retrieved_at"])))

    for scope, rows in by_scope.items():
        rows = [r for r in rows if r["data_status"] != "statistical_estimate"]
        # 4. monotonisitas selama pendaftaran (jumlah pelamar tidak boleh turun)
        for f in ("applicant_count", "submitted_count"):
            series = sorted([(r["timestamp"], r[f], r) for r in rows if r[f] is not None], key=lambda x: x[0])
            for (t0, v0, r0), (t1, v1, r1) in zip(series, series[1:]):
                if t1 != t0 and v1 < v0:
                    issues.append(("WARN", scope, "%s turun %d -> %d (%s -> %s); cek definisi/sumber"
                                   % (f, v0, v1, t0, t1)))
                # 5. anomali: lonjakan > 3x per hari
                dt = (_ts(t1) - _ts(t0)).total_seconds() / 86400
                if dt > 0 and v0 > 0 and (v1 / v0) ** (1 / max(dt, 1)) > 3:
                    issues.append(("INFO", scope, "%s naik %.1fx dalam %.1f hari (%s -> %s); wajar bila ada"
                                   " pengumuman baru, tetap verifikasi" % (f, v1 / v0, dt, t0, t1)))
        # 6. cross-source: timestamp sama, angka berbeda
        groups = defaultdict(list)
        for r in rows:
            groups[(r["timestamp"][:13], r["formation_type"])].append(r)
        for key, g in groups.items():
            for f in FUNNEL:
                vals = {(r["source_name"], r[f]) for r in g if r[f] is not None}
                if len({v for _, v in vals}) > 1:
                    issues.append(("CONFLICT", scope, "%s @ %s berbeda antar sumber: %s"
                                   % (f, key[0], "; ".join("%s=%s" % sv for sv in sorted(vals)))))
    return issues


def best_values(con, scope):
    """Nilai terbaru per field beserta sumbernya (tanpa merata-rata). Bila
    beberapa sumber pada waktu yang sama berbeda, yang berkredibilitas tertinggi
    ditampilkan sebagai utama dan sisanya tetap dilaporkan sebagai konflik."""
    rows = [r for r in db.observations(con, scope) if r["data_status"] != "statistical_estimate"]
    out = {}
    for f in FUNNEL:
        cand = [r for r in rows if r[f] is not None]
        if not cand:
            out[f] = None
            continue
        latest_ts = max(r["timestamp"] for r in cand)
        same = [r for r in cand if r["timestamp"] == latest_ts]
        same.sort(key=lambda r: -CREDIBILITY[r["data_status"]])
        out[f] = {"value": same[0][f], "timestamp": latest_ts, "source": same[0]["source_name"],
                  "source_url": same[0]["source_url"], "data_status": same[0]["data_status"],
                  "confidence": same[0]["confidence_level"],
                  "alternatives": [(r["source_name"], r[f]) for r in same[1:] if r[f] != same[0][f]]}
    return out


if __name__ == "__main__":
    con = db.connect()
    iss = check(con)
    for lvl, scope, msg in iss:
        print("[%s] %s: %s" % (lvl, scope, msg))
    print("%d temuan." % len(iss))
