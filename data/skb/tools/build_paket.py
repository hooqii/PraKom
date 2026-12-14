"""Susun komposisi paket tryout SKB yang tetap dan saling lepas (tidak ada soal yang sama antarpaket).

  python3 data/skb/tools/build_paket.py           # buat data/skb/paket.json bila belum ada
  python3 data/skb/tools/build_paket.py --append  # tambah paket baru (s.d. skb.N_PAKET) dari soal yang belum masuk paket;
                                                  # paket lama tidak berubah sehingga riwayat skornya tetap sebanding
  python3 data/skb/tools/build_paket.py --force   # susun ulang semua (riwayat skor per paket jadi tidak sebanding)

Per modul, soal diurutkan menurut (level, topik, id) lalu dibagikan secara greedy ke paket 1..5 (seimbangkan level lintas modul, lalu topik), sehingga topik dan
tingkat kognitif tersebar merata dan tiap paket memenuhi blueprint modul (17/17/17/17/16/16).
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from prakom import skb  # noqa: E402

OUT = skb.SKB / "paket.json"


def build(force=False, append=False):
    old = json.loads(OUT.read_text(encoding="utf-8"))["paket"] if OUT.exists() else {}
    if old and not (force or append):
        print("paket.json sudah ada; pakai --append untuk menambah paket baru atau --force untuk menyusun ulang")
        return old
    keep = old if append else {}
    used = {i for ids in keep.values() for i in ids}
    new_keys = [str(k) for k in range(len(keep) + 1, skb.N_PAKET + 1)]
    if not new_keys:
        raise SystemExit("sudah ada %d paket = skb.N_PAKET; naikkan N_PAKET dulu" % len(keep))
    bank = [q for q in skb.load_bank() if q["id"] not in used]
    paket = {k: [] for k in new_keys}
    lvl = Counter()   # (paket, level) lintas modul
    for m in skb.MODULES:
        qs = sorted((q for q in bank if q["modul"] == m["key"]), key=lambda q: (q["level"], q["topik"], q["id"]),
                    reverse=True)  # C4 dulu agar soal tersulit dibagi paling awal
        need = m["blueprint"] * len(new_keys)
        if len(qs) < need:
            raise SystemExit("modul %s: %d soal < %d" % (m["key"], len(qs), need))
        mod = Counter()
        last_topik = {}
        for q in qs[:need]:
            # paket yang kuota modulnya belum penuh; utamakan yang paling sedikit punya level ini (lintas modul),
            # lalu yang belum mendapat topik ini, lalu yang paling sedikit soal modul ini.
            cand = [k for k in paket if mod[k] < m["blueprint"]]
            k = min(cand, key=lambda k: (lvl[(k, q["level"])], last_topik.get((k, q["topik"]), 0), mod[k], int(k)))
            paket[k].append(q["id"])
            mod[k] += 1
            lvl[(k, q["level"])] += 1
            last_topik[(k, q["topik"])] = last_topik.get((k, q["topik"]), 0) + 1
    paket = dict(keep, **paket)
    doc = {"keterangan": "Komposisi tetap %d paket tryout SKB; dibuat oleh data/skb/tools/build_paket.py. Jangan diubah "
                         "manual agar skor antarpercobaan pada paket yang sama tetap sebanding. Paket 6 = format 2026 "
                         "(ditambahkan dengan --append; lebih banyak soal kasus & regulasi)." % len(paket),
           "blueprint": {m["key"]: m["blueprint"] for m in skb.MODULES}, "paket": paket}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    byid = {q["id"]: q for q in skb.load_bank()}
    for k, ids in paket.items():
        print("paket", k, len(ids), dict(Counter(byid[x]["modul"] for x in ids)), dict(Counter(byid[x]["level"] for x in ids)))
    return doc


if __name__ == "__main__":
    build("--force" in sys.argv, "--append" in sys.argv)
