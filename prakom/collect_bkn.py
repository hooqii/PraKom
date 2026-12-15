"""Rekap jumlah pelamar BKN (nasional & seluruh BPS) -> data/seed_observations.csv, otomatis.

BKN mengumumkan jumlah pelamar per instansi lewat infografik di Instagram, bukan lewat API. Kita TIDAK mengambil
data dari Instagram. Sumbernya halaman publik Analitica, yang menyalin setiap infografik BKN (tanggal & jam rilis)
ke blok JSON <script id="pc-data">. Angkanya sudah dicocokkan dengan kutipan media untuk rilis 4, 8, 11, 13, dan
14 Des 2026, dan semuanya identik.

- Satu rilis = satu tanggal. Bila sudah ada baris dari sumber mana pun untuk (scope, tanggal), rilis itu dilewati.
  Dengan begitu baris dari media (kepercayaan lebih tinggi) tidak diduplikasi.
- Baris baru ditandai community_reported / medium: situs pihak ketiga yang menyalin rilis resmi.
- Bila jaringan gagal atau format halaman berubah, pemanggil tetap jalan (autoupdate tidak boleh crash).
"""
import csv
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone

from .config import DATA, TARGET

SOURCE_URL = "https://analitica.id/tools/jumlah-pendaftar-cpns-2026"
SOURCE_NAME = "Analitica (salinan infografik BKN @BKNgoidofficial)"
SEED = DATA / "seed_observations.csv"
WIB = timezone(timedelta(hours=7))
BPS_CODE = "bps"


def fetch(url=SOURCE_URL, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; prakom-monitor/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def parse(html):
    """-> list of dict(ts, nasional=(pilih, submit), bps=(pilih, submit) | None), urut waktu."""
    m = re.search(r'<script[^>]*id="pc-data"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        raise ValueError("blok JSON pc-data tidak ditemukan (format halaman berubah?)")
    data = json.loads(m.group(1))
    out = []
    for s in data.get("snapshots") or []:
        jam = re.match(r"(\d{1,2})[.:](\d{2})", s.get("waktu") or "")
        h, mi = (int(jam.group(1)), int(jam.group(2))) if jam else (12, 0)
        d = datetime.strptime(s["tanggal"], "%Y-%m-%d").replace(hour=h, minute=mi, tzinfo=WIB)
        bps = next((r for r in s.get("rows") or [] if r.get("kode") == BPS_CODE), None)
        nat = (int(s["total_pelamar"]), int(s["total_submit"]))
        b = (int(bps["pelamar"]), int(bps["submit"])) if bps else None
        for name, v in (("nasional", nat), ("bps", b)):
            if v and not (0 <= v[1] <= v[0]):
                raise ValueError("angka tidak masuk akal %s %s: %s" % (s["tanggal"], name, v))
        out.append({"ts": d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "label": s.get("waktu") or "",
                    "tanggal": s["tanggal"], "nasional": nat, "bps": b})
    return sorted(out, key=lambda x: x["ts"])


def _wib_date(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(WIB).date().isoformat()


def update_seed(html=None, path=SEED):
    """Tambah rilis BKN yang belum tercatat. -> list baris baru (dict). Tidak menulis apa pun bila tidak ada."""
    snaps = parse(html if html is not None else fetch())
    with open(path, encoding="utf-8") as f:
        rd = csv.DictReader(f)
        cols, old = rd.fieldnames, list(rd)
    have = {(o["scope"], _wib_date(o["timestamp"])) for o in old if o.get("applicant_count")}
    new = []
    for s in snaps:
        for scope, v in (("NASIONAL", s["nasional"]), ("BPS_ALL", s["bps"])):
            if not v or (scope, s["tanggal"]) in have:
                continue
            rec = {c: "" for c in cols}
            rec.update(timestamp=s["ts"], source_url=SOURCE_URL, source_name=SOURCE_NAME, scope=scope,
                       applicant_count=str(v[0]), submitted_count=str(v[1]), data_status="community_reported",
                       confidence_level="medium",
                       notes="Rilis BKN %s %s; diambil otomatis.%s" % (
                           s["tanggal"], s["label"], " Agregat SELURUH BPS." if scope == "BPS_ALL" else ""))
            if scope == "BPS_ALL":
                rec.update(institution=TARGET["institution"], quota="7285")
            new.append(rec)
    if new:
        with open(path, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            for rec in new:
                w.writerow(rec)
    return new


if __name__ == "__main__":
    for r in update_seed():
        print(r["timestamp"], r["scope"], r["applicant_count"], r["submitted_count"])
