"""Gabungkan batch soal format ringkas ke bank soal.

Format ringkas per soal: {"t": topik, "l": level, "s": soal, "o": [5 opsi], "k": huruf kunci, "p": pembahasan, "r": rujukan}
Nama file batch menentukan modul: IE_*.json, ML_*.json, PD_*.json, MR_*.json, INF_*.json, SIM_*.json.

  python3 data/skb/tools/merge_batch.py DIR_BATCH          # dry run: cek validitas, kemiripan, bias panjang
  python3 data/skb/tools/merge_batch.py DIR_BATCH --write  # tulis ke data/skb/soal/

Posisi kunci diratakan (A–E bergiliran, urutan acak berbenih) dengan memindahkan opsi benar; urutan distraktor dipertahankan.
"""
import difflib
import glob
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOAL = ROOT / "soal"
TARGET = {"IE": ("01-it-enterprise", "IE-%03d", False), "ML": ("02-manajemen-layanan-ti", "ML-%03d", False),
          "PD": ("03-pengelolaan-data", "PD-%03d", False), "MR": ("04-manajemen-risiko-ti", "MR-%03d", False),
          "INF": ("06-infrastruktur-ti", "INF-%03d", True), "SIM": ("07-si-multimedia", "SIM-%03d", True)}
L = "ABCDE"


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower())).strip()


def main(d, write):
    existing = []
    for f in sorted(SOAL.glob("*.json")):
        existing += json.loads(f.read_text(encoding="utf-8"))
    ex_norm = [(q["id"], norm(q["soal"])) for q in existing]
    batches = {}
    for f in sorted(glob.glob(str(Path(d) / "*.json"))):
        mod = Path(f).stem.split("_")[0]
        batches.setdefault(mod, []).extend(json.loads(Path(f).read_text(encoding="utf-8")))
    errs, warn, longest, n = [], [], 0, 0
    new_norm = []
    out = {}
    for mod, items in batches.items():
        fname, pat, sup = TARGET[mod]
        path = SOAL / (fname + ".json")
        cur = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        start = max([int(q["id"].split("-")[1]) for q in cur if q["id"].startswith(pat.split("-")[0] + "-")] + [0]) + 1
        rng = random.Random("paket-%s" % mod)
        seq = []
        while len(seq) < len(items):
            blk = list(L)
            rng.shuffle(blk)
            seq += blk
        recs = []
        for i, q in enumerate(items):
            tag = "%s#%d" % (mod, i + 1)
            if len(q["o"]) != 5 or len(set(q["o"])) != 5 or q["k"] not in L:
                errs.append("%s opsi/kunci tidak valid" % tag)
                continue
            s = norm(q["s"])
            for oid, os_ in ex_norm + new_norm:
                r = difflib.SequenceMatcher(None, s, os_).ratio()
                if r > 0.72:
                    warn.append("%s mirip %s (%.2f): %s" % (tag, oid, r, q["s"][:70]))
            new_norm.append((tag, s))
            correct = q["o"][L.index(q["k"])]
            others = [o for o in q["o"] if o != correct]
            pos = L.index(seq[i])
            opts = others[:pos] + [correct] + others[pos:]
            n += 1
            if len(correct) == max(len(o) for o in opts) and sum(len(o) == len(correct) for o in opts) == 1:
                longest += 1
                warn.append("%s kunci = opsi terpanjang: %s" % (tag, q["s"][:60]))
            rec = {"id": pat % (start + i), "topik": q["t"], "level": q["l"], "soal": q["s"],
                   "opsi": dict(zip(L, opts)), "kunci": seq[i], "pembahasan": q["p"], "ref": q["r"]}
            if sup:
                rec["suplemen"] = True
            recs.append(rec)
        out[path] = cur + recs
    print("soal baru: %d | per modul: %s" % (n, {m: len(v) for m, v in batches.items()}))
    print("kunci = opsi terpanjang (unik): %d (%.0f%%)" % (longest, 100.0 * longest / max(1, n)))
    for w in warn:
        if "mirip" in w:
            print("MIRIP:", w)
    for e in errs:
        print("ERROR:", e)
    if write and not errs:
        for path, recs in out.items():
            path.write_text(json.dumps(recs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("ditulis", path.name, len(recs))
    return warn


if __name__ == "__main__":
    w = main(sys.argv[1], "--write" in sys.argv)
    if "--long" in sys.argv:
        print("\n".join(x for x in w if "terpanjang" in x))
