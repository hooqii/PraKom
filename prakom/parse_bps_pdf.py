"""Hitung peserta Prakom BPS Aceh dari PDF pengumuman resmi BPS/BKN.

Sumber angka AKTUAL yang paling realistis:
  * Pengumuman hasil seleksi administrasi (rencana 5-8 Jan 2027)  -> administrative_pass_count
  * Pengumuman hasil SKD (rencana 1-7 Mar 2027)                    -> skd_attendance/pass/skb
Format acuan: laporan "Aplikasi Pengolahan Nilai SSCASN" yang dipakai BPS 2024
(header per formasi: 'Jabatan Formasi JFxxxxx ...', 'Lokasi Formasi', 'Jenis Formasi';
baris peserta diawali nomor 17 digit; kolom keterangan P/L, P, TL, TH, TMS, APS).

Privasi: hanya MENGHITUNG baris. Nama, tanggal lahir, dan nomor peserta tidak
disimpan dan tidak dicetak.

Format 2026 belum diketahui -> keluaran selalu ditandai perlu dicek manual
sebelum dimasukkan sebagai verified_official (lihat `run.py add-official`).
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ID_RE = re.compile(r"\b\d{17}\b")
CODE_RE = re.compile(r"(?<![A-Za-z/])(P/L|TMS-1|TMS|APS|TL|TH|P)(?![A-Za-z/])")
NUM_RE = re.compile(r"\b\d+[.,]\d+\b")
JAB_RE = re.compile(r"Jabatan Formasi\s+(JF\d+)?\s*([A-Z][A-Z /-]+)", re.I)
JENIS_RE = re.compile(r"Jenis Formasi\s+\d*\s*([A-Z][A-Z /]+?)\s+\d", re.I)


def pdf_text_pages(path):
    path = Path(path)
    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8").split("\f")
    try:
        from pypdf import PdfReader  # pip install pypdf
        return [p.extract_text() or "" for p in PdfReader(str(path)).pages]
    except ImportError:
        # fallback: pdftotext (poppler) jika ada
        out = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True)
        return out.stdout.split("\f")


def count(path, jab_kw="PRANATA KOMPUTER", loc_kw="ACEH"):
    pages = pdf_text_pages(path)
    ctx = {"jab": None, "loc": None, "jenis": None}
    groups = {}
    for text in pages:
        up = text.upper()
        m = JAB_RE.search(text)
        if m:
            ctx["jab"] = m.group(2).strip().upper()
            # lokasi: baris pertama yang memuat 'BADAN PUSAT STATISTIK |' atau 'PROVINSI'
            loc = re.search(r"(BADAN PUSAT STATISTIK \|[^\n]+|PROVINSI [A-Z ]+)", up)
            ctx["loc"] = loc.group(1).strip() if loc else None
            j = JENIS_RE.search(text)
            ctx["jenis"] = j.group(1).strip().upper() if j else None
        if not (ctx["jab"] and jab_kw in ctx["jab"] and ctx["loc"] and loc_kw in ctx["loc"]):
            continue
        key = (ctx["jab"], ctx["loc"], ctx["jenis"])
        g = groups.setdefault(key, {"rows": 0, "codes": Counter(), "pages": 0})
        g["pages"] += 1
        ids = list(ID_RE.finditer(text))
        g["rows"] += len(ids)
        for a, b in zip(ids, ids[1:] + [None]):
            seg = text[a.end(): b.start() if b else len(text)]
            # kode keterangan = token kode pertama SETELAH angka desimal terakhir di baris
            nums = list(NUM_RE.finditer(seg))
            tail = seg[nums[-1].end():] if nums else seg
            m = CODE_RE.search(tail)
            if m:
                g["codes"][m.group(1)] += 1
    out = []
    for (jab, loc, jenis), g in groups.items():
        c = g["codes"]
        out.append({
            "job_title": jab, "placement": loc, "formation_type": jenis, "pages": g["pages"],
            "rows_listed": g["rows"],
            "codes": dict(c),
            # Turunan (hanya bermakna untuk PDF hasil SKD):
            "skd_attendance_count": (g["rows"] - c["TH"]) if c else None,
            "skd_pass_count": (c["P/L"] + c["P"]) if c else None,
            "skb_count": c["P/L"] if c else None,
            "needs_manual_check": True,
        })
    return out


if __name__ == "__main__":
    import json
    for r in count(sys.argv[1], *(sys.argv[2:4])):
        print(json.dumps(r, ensure_ascii=False))
