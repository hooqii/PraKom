# Prakom BPS Aceh — Applicant Intelligence (CPNS 2026)

Sistem riset dan pemantauan untuk formasi **Pranata Komputer Ahli Pertama, BPS Provinsi Aceh** (11 umum + 1 disabilitas).
Temuan lengkap ada di [docs/LAPORAN_RISET.md](docs/LAPORAN_RISET.md), dan draf permohonan PPID di
[docs/PERMOHONAN_INFORMASI_PPID.md](docs/PERMOHONAN_INFORMASI_PPID.md).

**Intinya:** jumlah pelamar per formasi tidak dipublikasikan selama pendaftaran. Sistem ini (1) memantau sumber resmi
dan mendeteksi bila data itu muncul, (2) mencatat rekap agregat BKN beserta sumbernya, (3) menghitung angka aktual dari PDF
resmi BPS saat terbit (Jan & Mar 2027), dan (4) memberi estimasi berlabel jelas di antara rilis-rilis tersebut.

## Pemakaian

```bash
python3 run.py init            # sekali: DB + data awal terverifikasi
python3 run.py dashboard       # bangun out/dashboard.html, lalu buka di browser
python3 run.py add             # catat rekap BKN baru (scope BPS_ALL / NASIONAL), lengkap dengan URL sumber
python3 run.py collect         # cek API publik SSCASN (maks 1x/6 jam) + deteksi field baru
python3 run.py validate        # konflik antarsumber, konsistensi funnel
python3 run.py estimate        # jalankan model; asumsi di data/model_params.json

# Saat BPS menerbitkan hasil administrasi (5–8 Jan 2027) / SKD (1–7 Mar 2027):
pip install pypdf
python3 run.py add-official path/ke/lampiran.pdf   # hitung baris Prakom Aceh, konfirmasi manual, simpan sebagai resmi
```

## Prinsip data

- Field yang tidak diketahui disimpan `NULL`, tidak pernah diisi angka buatan.
- Setiap angka punya `source_url`, `timestamp` (waktu data), `retrieved_at`, `data_status`
  (`verified_official`, `official_aggregate`, `independently_reported`, `community_reported`, `statistical_estimate`),
  dan `confidence_level`.
- Bila sumber berbeda, keduanya disimpan dan ditampilkan sebagai konflik, tidak dirata-rata.
- Agregat BPS tidak pernah ditampilkan sebagai jumlah Prakom Aceh.
- Parser PDF hanya menghitung baris; nama dan nomor peserta tidak disimpan.
- Collector hanya memakai endpoint publik yang juga dipanggil halaman resmi SSCASN, dengan jeda panjang dan tanpa kredensial.

## Belajar & Tryout SKB

```bash
python3 run.py serve      # buka http://127.0.0.1:8765 — Dashboard · Belajar SKB · Tryout SKB (hasil tersimpan ke SQLite)
python3 run.py skb        # validasi bank soal + bangun ulang out/belajar.html & out/tryout.html
```

- **Materi** (`data/skb/materi/*.md`): ringkasan 4 modul Pusdiklat BPS 2022 dari `SKB_Materi/` (IT Enterprise,
  Manajemen Layanan TI, Pengelolaan Data, Manajemen Risiko TI), lengkap dengan rujukan halaman dan daftar jebakan soal.
- **Bank soal** (`data/skb/soal/*.json`): 500 soal = 340 dari 4 modul (85 per modul) + 160 suplemen Infrastruktur TI dan
  SI & Multimedia (pengetahuan umum TI & regulasi SPBE/SDI/PDP, **bukan dari modul Anda**). Tiap soal punya kunci, pembahasan,
  dan rujukan.
- **5 paket tryout** (`data/skb/paket.json`): masing-masing 100 soal / 90 menit, **tidak ada soal yang sama antarpaket**.
  Kisi-kisi tiap paket sama: IT Enterprise 17 · Manajemen Layanan TI 17 · Pengelolaan Data 17 · Manajemen Risiko TI 17 ·
  Infrastruktur TI 16 · SI & Multimedia 16 (enam materi pokok SKB Prakom 2024 yang dipetakan ke tiga bidang uraian tugas
  SSCASN 2026; bobotnya **asumsi**). Level kognitif juga seimbang antarpaket. Komposisi tetap agar skor ulangan sebanding;
  susun ulang hanya dengan `python3 data/skb/tools/build_paket.py --force`.
- **Simulasi**: +5 benar / 0 salah-kosong. Urutan soal & opsi diacak, topik disembunyikan, ada grid nomor + ragu-ragu, sesi tahan
  refresh, dan pengumpulan otomatis saat waktu habis. Formatnya mengikuti kutipan KepmenPANRB 674/2026 dari pihak ketiga,
  **belum diverifikasi**. Setelah kelima paket selesai tersedia *simulasi acak* dari seluruh bank.
- **Latihan per modul** dengan umpan balik langsung dan **ulangi soal yang salah**. Opsi *jaga paket tetap segar* (default)
  hanya memakai soal dari paket yang sudah dikerjakan.
- Menambah soal: tulis batch format ringkas lalu `python3 data/skb/tools/merge_batch.py DIR [--write]` (cek kemiripan & bias panjang opsi).
- **Dashboard → "Kesiapan SKD + SKB"**: tren skor tryout berlabel paket, status 5 paket, akurasi per modul (modul terlemah ditandai), dan proyeksi
  nilai akhir = SKD/5,5×40% + SKB×60%.
- Bila halaman dibuka langsung dari file (tanpa `serve`), hasil disimpan di browser dan dikirim otomatis saat server aktif.
- Teks OCR modul (untuk audit) ada di `data/skb/sumber_ocr/`.
