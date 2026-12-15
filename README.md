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
# atau sekali jalan (tulis ke CSV + DB + bangun ulang dashboard); WAKTU dalam UTC:
python3 run.py pelamar 2026-12-15T05:00:00Z --bps 118400 61900 --nasional 1452000 731000 \
  --sumber "CNBC Indonesia (mengutip unggahan BKN di Instagram)" --url https://... --kepercayaan medium
python3 run.py collect         # cek API publik SSCASN (maks 1x/jam) + deteksi field baru
python3 run.py autoupdate      # formasi + jadwal BPS + status.json (dipakai GitHub Actions tiap jam)
python3 run.py validate        # konflik antarsumber, konsistensi funnel
python3 run.py estimate        # jalankan model; asumsi di data/model_params.json

# Saat BPS menerbitkan hasil administrasi (5–8 Jan 2027) / SKD (1–7 Mar 2027):
pip install pypdf
python3 run.py add-official path/ke/lampiran.pdf   # hitung baris Prakom Aceh, konfirmasi manual, simpan sebagai resmi
```

## Pembaruan otomatis (GitHub Actions)

`.github/workflows/update-sscasn.yml` berjalan **tiap jam**: `python3 run.py autoupdate` mengambil API publik SSCASN
(formasi + jadwal BPS dari `/portal/api/tahapan`), menyimpan arsip ke `data/raw/sscasn/` **hanya bila isinya berubah**,
dan menulis `data/raw/sscasn/status.json` (bila berubah, atau paling sering tiap 6 jam sebagai tanda pemantauan masih
hidup). Bila ada perubahan, workflow commit ke `main`, lalu Vercel otomatis membangun ulang situs. Untuk **perubahan
penting** (field jumlah pelamar muncul, kuota Prakom Aceh berubah, jadwal BPS bergeser), workflow membuka *issue*
sehingga Anda mendapat notifikasi GitHub. Halaman yang sedang terbuka memeriksa `version.json` tiap 5 menit (dan saat
tab kembali aktif, atau lewat tombol "cek sekarang"): dashboard memuat `data.json` dan **menggambar ulang semua grafik
di tempat** (posisi gulir & tabel yang terbuka dipertahankan, tanpa reload), sedangkan halaman Belajar/Tryout
menampilkan tautan "data baru tersedia".

Jumlah pelamar tidak ada di API SSCASN. BKN merilisnya lewat infografik harian di Instagram, yang **tidak** diambil
langsung. `autoupdate` (dan `python3 run.py bkn`) membaca salinan rilis itu dari blok JSON di
[analitica.id](https://analitica.id/tools/jumlah-pendaftar-cpns-2026) (`prakom/collect_bkn.py`). Angka nasional dan
seluruh BPS ditambahkan ke `data/seed_observations.csv` hanya bila tanggal rilisnya belum tercatat. Angka situs ini sama
persis dengan kutipan media untuk semua rilis 4–14 Des. `deploy/build.py` juga menjalankannya di setiap build Vercel;
bila gagal, build tetap jalan. Bila situs itu berhenti diperbarui, rekap tetap bisa dimasukkan lewat `run.py pelamar`
atau dengan mengedit CSV di GitHub.

**Bila workflow tidak pernah jalan** (tab Actions kosong): buka Settings → Actions → General, pilih *Allow all actions*,
lalu Actions → "Update data SSCASN" → *Run workflow* sekali. GitHub kadang baru menjalankan jadwal (`schedule`) di repo
baru setelah workflow pernah dijalankan manual. Jadwal juga nonaktif otomatis setelah 60 hari tanpa aktivitas repo.

**Grafik di dashboard** (semua punya tooltip dan tabel data):
corong seleksi Prakom Aceh (median + P10–P90 sampai 11 kursi) · pelamar & submit seluruh BPS dengan proyeksi sampai
pendaftaran ditutup · pelamar baru per hari vs laju yang dibutuhkan proyeksi · % submit BPS vs nasional · pangsa BPS
dari pelamar nasional vs pangsa kursi · pelamar per kursi (nasional, BPS, Prakom Aceh) · kuota per provinsi ·
benchmark SKD 2024 · linimasa jadwal dengan penanda hari ini · kesiapan tryout.

- Jalankan manual: tab **Actions → Update data SSCASN → Run workflow**, atau lokal `python3 run.py autoupdate`.
- Bila Vercel tidak men-deploy commit dari bot, buat *Deploy Hook* di Vercel lalu simpan URL-nya sebagai secret
  repositori `VERCEL_DEPLOY_HOOK`.
- Jumlah pelamar per formasi tetap **tidak tersedia** di API selama pendaftaran; yang dipantau adalah kuota, jadwal, dan
  munculnya field baru.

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
  Ditambah sub-materi hasil riset 14 Des 2026: **Analisis Bentuk Soal SKB 2026** (ketentuan resmi vs belum terverifikasi,
  tipe soal, audit bank soal), **Infrastruktur TI**, **SI & Multimedia**, dan **Regulasi TI Pemerintah & Konteks BPS**
  (SPBE, Arsitektur SPBE, SDI, PDP, PSTE, JF Prakom). Tiga yang terakhir adalah **suplemen**, bukan dari modul Anda.
- **Bank soal** (`data/skb/soal/*.json`): 600 soal = 408 dari 4 modul (102 per modul) + 192 suplemen Infrastruktur TI dan
  SI & Multimedia (pengetahuan umum TI & regulasi SPBE/SDI/PDP, **bukan dari modul Anda**). Tiap soal punya kunci, pembahasan,
  dan rujukan.
- **6 paket tryout** (`data/skb/paket.json`): masing-masing 100 soal / 90 menit, **tidak ada soal yang sama antarpaket**.
  **Paket 6 = format 2026**: ±70% soal kasus, ditambah regulasi & konteks BPS, level C3–C4 dominan.
  Kisi-kisi tiap paket sama: IT Enterprise 17 · Manajemen Layanan TI 17 · Pengelolaan Data 17 · Manajemen Risiko TI 17 ·
  Infrastruktur TI 16 · SI & Multimedia 16 (enam materi pokok SKB Prakom 2024 yang dipetakan ke tiga bidang uraian tugas
  SSCASN 2026; bobotnya **asumsi**). Level kognitif juga seimbang antarpaket. Komposisi tetap agar skor ulangan sebanding;
  paket baru ditambahkan tanpa mengubah paket lama dengan `build_paket.py --append` (setelah menaikkan `N_PAKET`);
  susun ulang semua hanya dengan `python3 data/skb/tools/build_paket.py --force`.
- **Simulasi**: +5 benar / 0 salah-kosong. Urutan soal & opsi diacak, topik disembunyikan, ada grid nomor + ragu-ragu, sesi tahan
  refresh, dan pengumpulan otomatis saat waktu habis. Formatnya mengikuti kutipan KepmenPANRB 674/2026 dari pihak ketiga,
  **belum diverifikasi**. Setelah semua paket selesai tersedia *simulasi acak* dari seluruh bank.
- **Latihan per modul** dengan umpan balik langsung dan **ulangi soal yang salah**. Opsi *jaga paket tetap segar* (default)
  hanya memakai soal dari paket yang sudah dikerjakan.
- **Review setelah submit** (tryout, simulasi, dan latihan):
  - **Diagnosis jawaban**:
    - Kalibrasi benar/salah × yakin/ragu, memakai tanda ragu-ragu.
    - Akurasi per jenis soal: konsep, kasus, negasi, hitung, urutan.
    - Akurasi per level C2/C3/C4.
    - Topik terlemah, dengan tautan ke materinya.
    - Tempo dibanding target ±54 dtk/soal, dan jawaban yang diganti.
  - **Rencana tindak lanjut** berurutan, dengan tombol filter, latihan modul, atau ulangi soal yang salah.
  - **Pembahasan per soal** untuk SEMUA soal, benar maupun salah, dengan filter. Tiap soal memuat:
    - alasan tiap opsi pengecoh salah;
    - pembahasan kunci;
    - tips (kata kunci, strategi jenis soal, saran sesuai status jawaban);
    - tautan ke bagian materi yang relevan.
  - Review 30 sesi terakhir disimpan di browser dan dapat dibuka lagi lewat tombol **Bahas** di tabel riwayat.
  - Pada latihan, alasan per opsi langsung muncul setelah menjawab.
- **Overlay pembahasan** (`data/skb/pembahasan/<MODUL>.txt`): alasan per opsi + tips, dipisah dari bank soal.
  - Format: blok-blok dipisah baris kosong. Baris pertama ID soal, lalu `X: alasan` untuk tiap opsi selain kunci, lalu `T: tips`. Baris `#` adalah komentar.
  - `python3 run.py skb` menolak build bila ada soal yang tanpa overlay, opsi yang tidak lengkap, atau ID yang tidak dikenal.
  - Jenis soal dan tautan materi ditentukan otomatis (`skb.enrich_bank`). Tautan materi dipilih dari halaman rujukan dan kecocokan kata.
- Menambah soal: tulis batch format ringkas lalu `python3 data/skb/tools/merge_batch.py DIR [--write]` (cek kemiripan & bias panjang opsi).
- **Dashboard → "Kesiapan SKD + SKB"**: tren skor tryout berlabel paket, status 6 paket, akurasi per modul (modul terlemah ditandai), dan proyeksi
  nilai akhir = SKD/5,5×40% + SKB×60%.
- Bila halaman dibuka langsung dari file (tanpa `serve`), hasil disimpan di browser dan dikirim otomatis saat server aktif.
- Teks OCR modul (untuk audit) ada di `data/skb/sumber_ocr/`.
