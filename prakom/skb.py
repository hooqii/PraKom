"""Bank soal, materi belajar, penyimpanan hasil tryout, dan server lokal untuk SKB Prakom BPS."""
import html
import json
import re
import uuid
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import db
from .config import DATA, OUT, PERSONAL

SKB = DATA / "skb"

# Blueprint per paket (ASUMSI distribusi; total 100 soal mengikuti format SKB CAT yang dikutip pihak ketiga).
# Disusun mengikuti 6 materi pokok SKB Prakom 2024 (Surat MenPANRB B/5457/M.SM.01.00/2024, dikutip pihak ketiga) yang
# dipetakan ke 3 bidang uraian tugas resmi di SSCASN 2026: Tata Kelola & Tata Laksana TI (IE, ML, PD, MR),
# Infrastruktur TI (INF), Sistem Informasi & Multimedia (SIM). Bobot dibuat hampir rata: 17/17/17/17/16/16.
N_PAKET = 6  # paket 1–5 = komposisi awal; paket 6 = "format 2026" (lebih banyak soal kasus & regulasi)
MODULES = [
    {"key": "IE", "files": ["01-it-enterprise"], "nama": "IT Enterprise", "blueprint": 17, "sumber": "modul",
     "bidang": "Tata Kelola & Tata Laksana TI"},
    {"key": "ML", "files": ["02-manajemen-layanan-ti"], "nama": "Manajemen Layanan TI", "blueprint": 17, "sumber": "modul",
     "bidang": "Tata Kelola & Tata Laksana TI"},
    {"key": "PD", "files": ["03-pengelolaan-data"], "nama": "Pengelolaan Data", "blueprint": 17, "sumber": "modul",
     "bidang": "Tata Kelola & Tata Laksana TI"},
    {"key": "MR", "files": ["04-manajemen-risiko-ti"], "nama": "Manajemen Risiko TI", "blueprint": 17, "sumber": "modul",
     "bidang": "Tata Kelola & Tata Laksana TI"},
    {"key": "INF", "files": ["05-suplemen-infra-si:Infrastruktur", "06-infrastruktur-ti"], "nama": "Infrastruktur TI (suplemen)",
     "blueprint": 16, "sumber": "suplemen", "bidang": "Infrastruktur TI"},
    {"key": "SIM", "files": ["05-suplemen-infra-si:!Infrastruktur", "07-si-multimedia"],
     "nama": "Sistem Informasi & Multimedia (suplemen)", "blueprint": 16, "sumber": "suplemen",
     "bidang": "Sistem Informasi & Multimedia"},
]
PAKET_LABEL = {"6": "Format 2026 · kasus & regulasi"}
RULES = {
    "n_soal": 100, "durasi_menit": 90, "benar": 5, "salah": 0, "kosong": 0, "skor_maks": 500,
    "status": "Format 100 soal/90 menit/+5 benar/0 salah-kosong dikutip banyak media & situs dari KepmenPANRB 674/2026 "
              "(dicek ulang 14 Des 2026) tetapi naskah primernya belum diverifikasi. Yang resmi (Pengumuman BPS B-2/02000/KP.100/2026): SKB dengan "
              "CAT BKN berbobot 60%, peserta SKB maks. 3× kebutuhan, pelaksanaan 30 Mar–6 Apr 2027.",
    "konversi": "Nilai SKB skala 100 = skor/5. Nilai akhir = (SKD/550×100)×40% + (SKB skala 100)×60% "
                "(pola integrasi BPS 2024: skor SKD ÷ 5,5 × 40% + nilai SKB × 60%).",
}

OFFICIAL = [
    ("Formasi", "Pranata Komputer Ahli Pertama, BPS, lokasi Provinsi Aceh — 11 umum + 1 disabilitas", "API SSCASN, 6 Des 2026"),
    ("Uraian tugas (SSCASN)", "Melaksanakan kegiatan Tata Kelola dan Tata Laksana TI, Infrastruktur TI, serta Sistem "
                              "Informasi dan Multimedia untuk menjamin terlaksananya proses bisnis instansi", "API SSCASN, field jobdesc"),
    ("Metode SKB", "SKB dengan CAT BKN, bobot 60% nilai akhir (SKD 40%)", "Pengumuman BPS B-2/02000/KP.100/2026"),
    ("Peserta SKB", "Paling banyak 3× kebutuhan berdasarkan peringkat SKD yang memenuhi nilai ambang batas → 33 kursi umum",
     "Pengumuman BPS B-2/02000/KP.100/2026"),
    ("Jadwal", "Hasil SKD 1–7 Mar 2027 · SKB CAT 30 Mar–6 Apr 2027 · hasil akhir 15–20 Apr 2027",
     "Pengumuman BPS B-2/02000/KP.100/2026, Tabel 4"),
]
UNVERIFIED = [
    ("SKD 2026 (pembanding)", "110 soal, 100 menit, maks. 550; ambang batas umum TWK 65 · TIU 80 · TKP 166",
     "Media nasional (CNBC Indonesia, Bisnis.com, Nov 2026) mengutip KepmenPANRB 674/2026"),
    ("Jumlah soal & durasi", "100 soal, 90 menit (80 soal bila materi dominan hitungan; 120 menit bagi disabilitas sensorik netra)",
     "Dikutip seragam oleh jadiasn.id, pajakku.com, latihancat.com, dll. dari KepmenPANRB 674/2026 (dicek 14 Des 2026)"),
    ("Penilaian", "Benar +5, salah/kosong 0 → maks. 500", "formasi-cpns.web.id"),
    ("Materi pokok (acuan 2024)", "IT Enterprise, Manajemen Layanan TI, Pengelolaan Data, Manajemen Risiko TI, Infrastruktur TI, "
                                  "Sistem Informasi & Multimedia", "rekrutmencpns.id, mengutip Surat MenPANRB B/5457/M.SM.01.00/2024; "
                                  "PDF resmi di bkn.go.id kini 404 (dicek 6 Des 2026). Per 14 Des 2026 materi pokok 2026 per jabatan "
                                  "belum terbit (juga dilaporkan jadiasn.id per 8 Des 2026)."),
    ("Tes tambahan SKB BPS", "Satu artikel pihak ketiga menyebut psikotes & wawancara untuk BPS, tanpa dokumen BPS",
     "Tidak didukung Pengumuman BPS B-2/02000/KP.100/2026 (hanya CAT BKN). Slot 'SKB Tambahan' 3–12 Apr 2027 di jadwal "
     "SSCASN ada di semua 23 instansi (templat BKN), bukan bukti khusus BPS. Pastikan di Pengumuman Jadwal SKB 24–29 Mar 2027."),
    ("Blueprint paket tryout", "17 IE · 17 ML · 17 PD · 17 MR · 16 Infrastruktur TI · 16 SI & Multimedia per paket; "
                               "Paket 6 berbentuk format 2026 (±70% kasus, plus regulasi)",
     "Asumsi sistem ini: 6 materi pokok dibobot hampir rata, dipetakan ke 3 bidang uraian tugas SSCASN"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS skb_attempts (
    id TEXT PRIMARY KEY, mode TEXT NOT NULL, started_at TEXT, finished_at TEXT NOT NULL,
    n_soal INTEGER, durasi_detik INTEGER, benar INTEGER, salah INTEGER, kosong INTEGER,
    skor INTEGER, skor_maks INTEGER, nilai_100 REAL,
    per_modul_json TEXT, salah_ids_json TEXT, saved_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS skd_scores (
    id TEXT PRIMARY KEY, tanggal TEXT NOT NULL, twk INTEGER, tiu INTEGER, tkp INTEGER, total INTEGER NOT NULL,
    sumber TEXT, saved_at TEXT NOT NULL
);
"""


def connect():
    con = db.connect()
    con.executescript(SCHEMA)
    cols = {r[1] for r in con.execute("PRAGMA table_info(skb_attempts)")}
    if "paket" not in cols:
        con.execute("ALTER TABLE skb_attempts ADD COLUMN paket INTEGER")
        con.commit()
    return con


# ---------------------------------------------------------------- bank & materi
def load_bank():
    out = []
    for m in MODULES:
        for spec in m["files"]:
            fname, _, flt = spec.partition(":")
            path = SKB / "soal" / (fname + ".json")
            if not path.exists():
                continue
            for q in json.loads(path.read_text(encoding="utf-8")):
                if flt and (q["topik"].startswith(flt.lstrip("!")) == flt.startswith("!")):
                    continue
                out.append(dict(q, modul=m["key"]))
    return out


def load_paket():
    """{'1': [id,...], ...} — komposisi paket tetap (dibuat sekali oleh data/skb/tools/build_paket.py)."""
    p = SKB / "paket.json"
    return json.loads(p.read_text(encoding="utf-8"))["paket"] if p.exists() else {}


def validate_bank(bank):
    errs, ids = [], set()
    for q in bank:
        if q["id"] in ids:
            errs.append("duplikat id %s" % q["id"])
        ids.add(q["id"])
        if set(q["opsi"]) != set("ABCDE") or q["kunci"] not in q["opsi"]:
            errs.append("opsi/kunci tidak valid %s" % q["id"])
        if len(set(q["opsi"].values())) != 5:
            errs.append("opsi duplikat %s" % q["id"])
    per = {m["key"]: sum(1 for q in bank if q["modul"] == m["key"]) for m in MODULES}
    for m in MODULES:
        if per[m["key"]] < m["blueprint"] * N_PAKET:
            errs.append("bank %s (%d) < %d paket × blueprint %d" % (m["key"], per[m["key"]], N_PAKET, m["blueprint"]))
    paket, byid, used = load_paket(), {q["id"]: q for q in bank}, set()
    if len(paket) != N_PAKET:
        errs.append("paket.json berisi %d paket, seharusnya %d" % (len(paket), N_PAKET))
    for k, ids in paket.items():
        if len(ids) != len(set(ids)):
            errs.append("paket %s punya soal ganda" % k)
        if used & set(ids):
            errs.append("paket %s berbagi soal dengan paket lain: %s" % (k, sorted(used & set(ids))[:5]))
        used |= set(ids)
        missing = [i for i in ids if i not in byid]
        if missing:
            errs.append("paket %s merujuk soal yang tidak ada: %s" % (k, missing[:5]))
            continue
        for m in MODULES:
            c = sum(1 for i in ids if byid[i]["modul"] == m["key"])
            if c != m["blueprint"]:
                errs.append("paket %s modul %s: %d soal, blueprint %d" % (k, m["key"], c, m["blueprint"]))
    return errs, per


_INLINE = [(re.compile(r"\*\*(.+?)\*\*"), r"<b>\1</b>"), (re.compile(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\w)"), r"<i>\1</i>"),
           (re.compile(r"`([^`]+)`"), r"<code>\1</code>")]


def _inline(s):
    s = html.escape(s, quote=False)
    for rx, rep in _INLINE:
        s = rx.sub(rep, s)
    return s


def md_to_html(md):
    """Konverter Markdown minimal: heading, paragraf, list (1 tingkat nested), tabel, inline bold/italic/code."""
    lines, out, i = md.splitlines(), [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", ln)
        if m:
            lvl = max(2, len(m.group(1)))  # ## -> h2, ### -> h3 (h1 = judul halaman)
            text = m.group(2)
            anchor = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
            out.append('<h%d id="%s">%s</h%d>' % (lvl, anchor, _inline(text), lvl))
            i += 1
            continue
        if ln.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            out.append('<div class="tbl"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
                "".join("<th>%s</th>" % _inline(c) for c in head),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % _inline(c) for c in r) for r in body)))
            continue
        if re.match(r"^\s*([-*]|\d+\.) ", ln):
            ordered = bool(re.match(r"^\s*\d+\. ", ln))
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.) ", lines[i]):
                ind = len(lines[i]) - len(lines[i].lstrip())
                txt = re.sub(r"^\s*([-*]|\d+\.) ", "", lines[i])
                i += 1
                while i < len(lines) and lines[i].strip() and not re.match(r"^\s*([-*]|\d+\.) ", lines[i]) \
                        and not lines[i].lstrip().startswith("|") and not lines[i].startswith("#"):
                    txt += " " + lines[i].strip()
                    i += 1
                items.append((ind, txt))
            tag = "ol" if ordered else "ul"
            html_items, open_sub = [], False
            for ind, txt in items:
                if ind >= 2 and html_items:
                    if not open_sub:
                        html_items[-1] = html_items[-1][:-5] + "<ul>"
                        open_sub = True
                    html_items[-1] += "<li>%s</li>" % _inline(txt)
                else:
                    if open_sub:
                        html_items[-1] += "</ul></li>"
                        open_sub = False
                    html_items.append("<li>%s</li>" % _inline(txt))
            if open_sub:
                html_items[-1] += "</ul></li>"
            out.append("<%s>%s</%s>" % (tag, "".join(html_items), tag))
            continue
        para = [ln.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3} |\s*\||\s*([-*]|\d+\.) )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(para)))
    return "\n".join(out)


# Halaman materi (urutan tampil). "mod" = modul bank soal untuk tombol latihan (None = lintas modul).
MATERI = [
    {"key": "FMT", "file": "00-analisis-bentuk-soal", "mod": None},
    {"key": "IE", "file": "01-it-enterprise", "mod": "IE"},
    {"key": "ML", "file": "02-manajemen-layanan-ti", "mod": "ML"},
    {"key": "PD", "file": "03-pengelolaan-data", "mod": "PD"},
    {"key": "MR", "file": "04-manajemen-risiko-ti", "mod": "MR"},
    {"key": "INF", "file": "05-infrastruktur-ti", "mod": "INF"},
    {"key": "SIM", "file": "06-si-multimedia", "mod": "SIM"},
    {"key": "REG", "file": "07-regulasi-ti-pemerintah", "mod": None},
]


def load_materi():
    res = []
    for m in MATERI:
        path = SKB / "materi" / (m["file"] + ".md")
        if not path.exists():
            continue
        md = path.read_text(encoding="utf-8")
        title = md.splitlines()[0].lstrip("# ").strip()
        body = "\n".join(md.splitlines()[1:])
        heads = re.findall(r"^## (.*)", body, re.M)
        res.append({"key": m["key"], "mod": m["mod"], "judul": title, "html": md_to_html(body),
                    "suplemen": m["mod"] not in ("IE", "ML", "PD", "MR"),
                    "toc": [(re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-"), h) for h in heads]})
    return res


# ---------------------------------------------------------------- pembahasan & review
# data/skb/pembahasan/<MODUL>.txt, satu blok per soal (dipisah baris kosong):
#   IE-001
#   A: kenapa opsi A salah        <- satu baris per opsi pengecoh (huruf asli di file soal, bukan huruf setelah diacak)
#   T: tips / kunci ingat
# Disimpan terpisah dari file soal agar bank soal tetap ringkas dan alat patch_* tidak perlu diubah.
PEMBAHASAN_DIR = SKB / "pembahasan"

# Strategi per jenis soal (diklasifikasi otomatis dari teks soal oleh jenis_soal()).
JENIS = {
    "konsep": {"nama": "Konsep / definisi",
               "tips": "Cari kata kunci di soal (\"disebut\", \"tujuan utama\", \"fokus\") lalu cocokkan dengan istilah baku "
                       "modul. Pengecoh biasanya istilah dari proses tetangga: tanyakan \"ini proses/tahap apa?\" sebelum melihat opsi."},
    "kasus": {"nama": "Kasus / penerapan",
              "tips": "Baca kalimat pertanyaan terakhir dulu, lalu tandai fakta kunci skenario (peran, masalah, batasan). Pilih "
                      "tindakan yang sesuai prosedur dan kewenangan pada tahap itu, bukan yang paling teknis atau paling drastis."},
    "negasi": {"nama": "Negasi (KECUALI / BUKAN)",
               "tips": "Ubah menjadi 5 pernyataan benar/salah; jawabannya satu-satunya yang SALAH. Kesalahan paling umum: lupa "
                       "kata negasinya dan memilih pernyataan yang benar. Lingkari kata KECUALI/BUKAN begitu membaca soal."},
    "hitung": {"nama": "Hitungan",
               "tips": "Tulis rumus dulu, baru masukkan angka. Cek satuan (jam/menit, bit/byte, 1000 vs 1024). Pengecoh hitungan "
                       "adalah hasil salah langkah yang umum, jadi angka yang \"terlihat wajar\" belum tentu benar."},
    "urutan": {"nama": "Urutan / langkah",
               "tips": "Susun urutan proses dari ingatan sebelum melihat opsi (mis. identifikasi → analisis → evaluasi → "
                       "penanganan), lalu cari posisi yang ditanya. Waspadai opsi yang benar tetapi untuk tahap sesudahnya."},
}
_RX_NEG = re.compile(r"\b(kecuali|bukan(?:lah)? (?:merupakan|termasuk|bagian|contoh|tujuan|ciri|manfaat|prinsip|fungsi)|"
                     r"tidak termasuk|tidak tepat|tidak benar|tidak sesuai|kurang tepat|yang salah)\b", re.I)
_RX_URUT = re.compile(r"\b(urutan|langkah (?:pertama|awal|selanjutnya|berikutnya)|tahap(?:an)? (?:pertama|awal|"
                      r"selanjutnya|berikutnya)|terlebih dahulu|paling awal|sebelum)\b", re.I)
_RX_HIT = re.compile(r"\b(hitung|berapa|besarnya|hasil perhitungan|jumlah host|ukuran berkas|kapasitas efektif)\b", re.I)
_RX_KASUS = re.compile(r"\b(sebuah|suatu|seorang|tim|anda|bps (?:provinsi|kabupaten|kota)|kepala|unit kerja|instansi|"
                       r"pegawai|organisasi x|kantor)\b", re.I)


def jenis_soal(q):
    s = q["soal"]
    if _RX_NEG.search(s):
        return "negasi"
    numeric = sum(1 for v in q["opsi"].values() if re.match(r"^\s*[\d.,]+\s*(%|[a-zA-Z/]{0,6})?\s*$", v))
    if re.search(r"\d", s) and (numeric >= 3 or _RX_HIT.search(s)):
        return "hitung"
    if _RX_URUT.search(s):
        return "urutan"
    if q.get("level") == "C4" or len(s) > 170 or (q.get("level") == "C3" and _RX_KASUS.search(s)):
        return "kasus"
    return "konsep"


def load_pembahasan():
    out = {}
    if not PEMBAHASAN_DIR.exists():
        return out
    for p in sorted(PEMBAHASAN_DIR.glob("*.txt")):
        for blk in re.split(r"\n\s*\n", p.read_text(encoding="utf-8").strip()):
            lines = [ln.strip() for ln in blk.splitlines() if ln.strip() and not ln.startswith("#")]
            if not lines:
                continue
            e = {"opsi": {}, "tips": "", "_file": p.name}
            for ln in lines[1:]:
                k, _, v = ln.partition(":")
                if k in ("A", "B", "C", "D", "E"):
                    e["opsi"][k] = v.strip()
                elif k == "T":
                    e["tips"] = v.strip()
                else:
                    e.setdefault("_bad", []).append(ln[:40])
            if lines[0] in out:
                e.setdefault("_bad", []).append("duplikat")
            out[lines[0]] = e
    return out


def validate_pembahasan(bank, extra):
    """Galat bila overlay salah bentuk; cakupan dilaporkan terpisah (soal tanpa overlay tetap punya pembahasan dasar)."""
    errs, byid = [], {q["id"]: q for q in bank}
    for qid, e in extra.items():
        q = byid.get(qid)
        if not q:
            errs.append("pembahasan untuk soal yang tidak ada: %s" % qid)
            continue
        want = set("ABCDE") - {q["kunci"]}
        got = set((e.get("opsi") or {}).keys())
        if got != want:
            errs.append("pembahasan %s: alasan opsi %s, seharusnya %s" % (qid, "".join(sorted(got)), "".join(sorted(want))))
        if not str(e.get("tips") or "").strip():
            errs.append("pembahasan %s: tips kosong" % qid)
        if e.get("_bad"):
            errs.append("pembahasan %s (%s): baris tidak dikenal %s" % (qid, e.get("_file"), e["_bad"]))
    return errs


_STOP = set("dan atau yang di ke dari untuk pada dengan dalam ini itu adalah sebagai oleh atas juga suplemen modul hlm bab "
            "the of and to in for vs umum pengetahuan dasar ti it".split())


def _tok(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) >= 3 and w not in _STOP}


def materi_index():
    """Bagian-bagian materi (h2/h3) beserta rentang halaman modul dan kata kuncinya, untuk tautan 'baca materi'."""
    idx = []
    for m in MATERI:
        if not m["mod"] and m["key"] != "REG":
            continue
        path = SKB / "materi" / (m["file"] + ".md")
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()[1:]
        cur_h2 = None
        for i, ln in enumerate(lines):
            h = re.match(r"^(##+) (.*)", ln)
            if not h or h.group(2).startswith("Jebakan"):
                continue
            body = []
            for ln2 in lines[i + 1:]:
                if re.match(r"^##+ ", ln2):
                    break
                body.append(ln2)
            text = h.group(2)
            pg = re.search(r"hlm\. (\d+)[–-](\d+)", text)
            if len(h.group(1)) == 2:
                cur_h2 = (int(pg.group(1)), int(pg.group(2))) if pg else None
            idx.append({"key": m["key"], "mod": m["mod"], "lvl": len(h.group(1)),
                        "anchor": re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-"),
                        "label": re.sub(r"\s*\(hlm\.[^)]*\)", "", text), "pages": cur_h2,
                        "head": _tok(text), "body": _tok(" ".join(body))})
    return idx


def link_materi(q, idx):
    """Pilih bagian materi yang paling relevan: halaman rujukan modul (bila ada) + kecocokan kata kunci topik/rujukan."""
    words = _tok(q["topik"] + " " + q["ref"])
    pg = re.search(r"hlm\.\s*(\d+)", q["ref"])
    page = int(pg.group(1)) if pg else None
    best, best_s = None, 0.0
    for s in idx:
        if s["mod"] != q["modul"] and s["key"] != "REG":
            continue
        sc = 3.0 * len(words & s["head"]) + 1.0 * len(words & s["body"])
        if page and s["pages"] and s["pages"][0] <= page <= s["pages"][1]:
            sc += 6
        if s["key"] == "REG":
            sc -= 2  # modul sendiri didahulukan; regulasi hanya bila jelas lebih cocok
        sc += 0.5 * (s["lvl"] == 3)  # bagian yang lebih spesifik menang bila seri
        if sc > best_s:
            best, best_s = s, sc
    if not best or best_s < 3:
        key = next((m["key"] for m in MATERI if m["mod"] == q["modul"]), None)
        return {"key": key, "anchor": "", "label": "Ringkasan modul"} if key else None
    return {"key": best["key"], "anchor": best["anchor"], "label": best["label"]}


def enrich_bank(bank):
    """Tambahkan alasan per opsi, tips, jenis soal, dan tautan materi ke tiap soal (untuk halaman Tryout)."""
    extra, idx = load_pembahasan(), materi_index()
    for q in bank:
        e = extra.get(q["id"]) or {}
        q["alasan"] = e.get("opsi") or {}
        q["tips"] = e.get("tips") or ""
        q["jenis"] = jenis_soal(q)
        q["materi"] = link_materi(q, idx)
    return bank, extra


# ---------------------------------------------------------------- penyimpanan
def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def save_attempt(con, a):
    req = ("id", "mode", "finished_at", "n_soal", "benar", "salah", "kosong", "skor", "skor_maks")
    if not all(k in a for k in req):
        raise ValueError("field kurang")
    con.execute("INSERT OR IGNORE INTO skb_attempts (id,mode,started_at,finished_at,n_soal,durasi_detik,benar,salah,kosong,"
                "skor,skor_maks,nilai_100,per_modul_json,salah_ids_json,saved_at,paket) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (str(a["id"])[:64], a["mode"], a.get("started_at"), a["finished_at"], int(a["n_soal"]),
                 int(a.get("durasi_detik") or 0), int(a["benar"]), int(a["salah"]), int(a["kosong"]), int(a["skor"]),
                 int(a["skor_maks"]), round(100.0 * int(a["skor"]) / max(1, int(a["skor_maks"])), 2),
                 json.dumps(a.get("per_modul") or {}), json.dumps(a.get("salah_ids") or []), now(),
                 int(a["paket"]) if str(a.get("paket") or "").isdigit() and 1 <= int(a["paket"]) <= N_PAKET else None))
    con.commit()


def save_skd(con, s):
    twk, tiu, tkp = (int(s[k]) if str(s.get(k, "")).strip() else None for k in ("twk", "tiu", "tkp"))
    total = int(s.get("total") or sum(v for v in (twk, tiu, tkp) if v is not None))
    if not (0 < total <= 550):
        raise ValueError("total SKD harus 1–550")
    con.execute("INSERT OR IGNORE INTO skd_scores (id,tanggal,twk,tiu,tkp,total,sumber,saved_at) VALUES (?,?,?,?,?,?,?,?)",
                (str(s.get("id") or uuid.uuid4()), s.get("tanggal") or now()[:10], twk, tiu, tkp, total,
                 s.get("sumber") or "tryout", now()))
    con.commit()


def state(con):
    att = [dict(r) for r in con.execute("SELECT * FROM skb_attempts ORDER BY finished_at")]
    for a in att:
        a["per_modul"] = json.loads(a.pop("per_modul_json") or "{}")
        a["salah_ids"] = json.loads(a.pop("salah_ids_json") or "[]")
    skd = [dict(r) for r in con.execute("SELECT * FROM skd_scores ORDER BY tanggal, saved_at")]
    best_skd = max([s["total"] for s in skd] + [PERSONAL["best_tryout"]])
    tryouts = [a for a in att if a["mode"] == "tryout"]
    last = tryouts[-1] if tryouts else None

    def akhir(skd_total, skb100):
        return round(skd_total / 5.5 * 0.4 + skb100 * 0.6, 2)

    proj = None
    if last:
        proj = {"skb_100": last["nilai_100"], "skd_best": best_skd, "akhir": akhir(best_skd, last["nilai_100"]),
                "akhir_target": akhir(PERSONAL["target_skd"], last["nilai_100"])}
    # akurasi per modul dari seluruh tryout + latihan
    agg = {}
    for a in att:
        for k, v in a["per_modul"].items():
            g = agg.setdefault(k, [0, 0])
            g[0] += v.get("benar", 0)
            g[1] += v.get("n", 0)
    per_paket = {}
    for k in range(1, N_PAKET + 1):
        xs = [a for a in tryouts if a.get("paket") == k]
        per_paket[str(k)] = {"n": len(xs), "best": max((a["skor"] for a in xs), default=None),
                             "last": xs[-1]["skor"] if xs else None, "last_at": xs[-1]["finished_at"] if xs else None}
    return {"attempts": att, "skd": skd, "best_skd": best_skd, "personal": PERSONAL, "proyeksi": proj,
            "per_paket": per_paket, "n_paket": N_PAKET,
            "akurasi_modul": {k: {"benar": b, "n": n, "pct": round(100 * b / n, 1) if n else None} for k, (b, n) in agg.items()},
            "modules": [{"key": m["key"], "nama": m["nama"]} for m in MODULES], "rules": RULES, "generated_at": now()}


# ---------------------------------------------------------------- server lokal
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(OUT), **kw)

    def log_message(self, fmt, *args):
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "/dashboard.html")
            self.end_headers()
            return
        if self.path.startswith("/api/state"):
            con = connect()
            try:
                return self._json(200, state(con))
            finally:
                con.close()
        return super().do_GET()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            return self._json(413, {"error": "terlalu besar"})
        try:
            data = json.loads(self.rfile.read(n) or b"{}")
            con = connect()
            try:
                if self.path == "/api/attempts":
                    save_attempt(con, data)
                elif self.path == "/api/skd":
                    save_skd(con, data)
                else:
                    return self._json(404, {"error": "unknown"})
            finally:
                con.close()
            return self._json(200, {"ok": True})
        except (ValueError, KeyError, TypeError) as e:
            return self._json(400, {"error": str(e)})


def serve(port=8765):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Buka http://127.0.0.1:%d/  (Ctrl+C untuk berhenti)" % port)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
