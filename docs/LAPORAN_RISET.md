# Laporan Riset: Applicant Intelligence Prakom BPS Aceh — CPNS 2026

**Waktu investigasi:** 6 Desember 2026, 11.53–12.20 UTC (18.53–19.20 WIB)
**Formasi:** Pranata Komputer Ahli Pertama · Badan Pusat Statistik · Provinsi Aceh · kode jabatan `JF0010504`

Label status data yang dipakai: **[RESMI]** dokumen/API resmi spesifik formasi · **[AGREGAT-RESMI]** angka resmi tetapi agregat ·
**[MEDIA]** media yang mengutip BKN · **[KOMUNITAS]** pihak ketiga/OSINT · **[ESTIMASI]** keluaran model.

---

## 1. Ringkasan eksekutif

1. **Jumlah pelamar per formasi Prakom BPS Aceh tidak tersedia secara publik saat ini.** API publik SSCASN hanya memuat kuota
   (field `jumlah`), tanpa jumlah pelamar atau submit. BKN hanya merilis rekap **per instansi** (seluruh BPS).
2. **Kuota resmi: 11 formasi umum + 1 penyandang disabilitas = 12**, dalam **satu formasi di tingkat "Provinsi Aceh"** (bukan per
   kabupaten). Ini menjelaskan angka 11/12/13 yang berbeda-beda di media: 11 = umum, 12 = umum + disabilitas. [RESMI]
3. **Kursi SKB formasi umum maksimal 33** (3× kebutuhan). Bobot akhir 40% SKD + 60% SKB (CAT BKN). [RESMI]
4. **Data BPS keseluruhan** (bukan Prakom Aceh): 4.991 pelamar (1 Des 09.49 WIB) → 28.378 pelamar / 9.191 submit (4 Des 11.00 WIB). [MEDIA]
5. **Estimasi** pelamar Prakom Aceh formasi umum yang submit saat pendaftaran ditutup: **±110–970 (median ±330)**, atau
   **±10–88 pelamar per kursi (median ±30)**. Rentangnya sengaja lebar karena parameter kuncinya, yaitu minat Prakom Aceh
   relatif terhadap rata-rata BPS, tidak dapat diukur dari data publik. [ESTIMASI]
6. Untuk masuk SKB, kamu kemungkinan perlu berada di **±5–39% teratas (median ±13%) peserta yang hadir SKD** pada formasi
   ini, sekaligus memenuhi nilai ambang batas. [ESTIMASI]
7. **Angka aktual pertama yang realistis:** pengumuman hasil seleksi administrasi BPS, **5–8 Januari 2027**. Pada siklus
   2024, BPS menerbitkan daftar lulus administrasi beserta lampiran per formasi; jumlah barisnya = jumlah lulus administrasi
   sebenarnya. Pada **1–7 Maret 2027** hasil SKD akan memberi angka kehadiran (kode TH), kelulusan ambang batas (P/L, P),
   dan peserta SKB (P/L). Sistem MVP sudah siap menghitung keduanya dari PDF tanpa menyimpan data pribadi.
8. Jalur paralel: **permohonan informasi publik** ke PPID BPS/BKN untuk angka agregat per formasi (draf di
   `docs/PERMOHONAN_INFORMASI_PPID.md`).

---

## 2. Hasil investigasi sumber data

| # | Sumber | URL | Jenis data | Tgl publikasi / waktu data | Diambil (UTC) | Kredibilitas | Sifat | Keterbatasan |
|---|---|---|---|---|---|---|---|---|
| 1 | API publik SSCASN — event | https://api-rekrutmen.bkn.go.id/portal/api/event | Daftar event seleksi | live | 2026-12-06 11:57 | Tinggi | Aktual | Hanya metadata event |
| 2 | API publik SSCASN — formasi | https://api-rekrutmen.bkn.go.id/portal/api/spf/01a1f6d0-b9de-7098-8ffc-ea929f5ad285 | Formasi, kuota, prodi, gaji, lokasi | live | 2026-12-06 12:03 | Tinggi | Aktual | **Tanpa jumlah pelamar**; ±45 MB, koneksi sering terputus |
| 3 | Pengumuman BPS B-2/02000/KP.100/2026 | https://casn.bps.go.id/assets/docs/2026/20261129-Pengumuman-Lowongan-CPNS-BPS-Tahun-2026.pdf | Syarat, jadwal, sistem kelulusan | 29 Nov 2026 | 2026-12-06 12:10 | Tinggi | Aktual | — |
| 4 | Lampiran rincian alokasi kebutuhan BPS 2026 | https://casn.bps.go.id/assets/docs/2026/Lampiran-Rincian-Alokasi-Kebutuhan-CPNS-BPS-TA-2026.pdf | Kuota per jabatan/lokasi/unit penempatan | 29 Nov 2026 | 2026-12-06 12:10 | Tinggi | Aktual | Tabel PDF sulit di-parse; SHA-256 `ec892931…d5ac` |
| 5 | Surat jadwal seleksi | https://casn.bps.go.id/assets/docs/2026/S-Instansi-Jadwal-Seleksi-CPNS-Tahun-2026.pdf | Jadwal | Nov 2026 | 2026-12-06 12:10 | Tinggi | Aktual | — |
| 6 | Databoks Katadata | https://databoks.katadata.co.id/ketenagakerjaan/statistik/6b10cec13dcf0/15-instansi-dengan-pelamar-cpns-2026-terbanyak-sementara-1-desember-2026 | Pelamar per instansi (BPS 4.991) | data 1 Des 09.49 WIB; terbit 3 Des | 2026-12-06 | Sedang | Agregat (mengutip BKN) | Sebagian berbayar; tanpa submit per instansi |
| 7 | CNBC Indonesia | https://www.cnbcindonesia.com/news/20261206044219-4-791403/pelamar-cpns-tembus-570546-orang-instansi-ini-masih-sepi-pendaftar | Pelamar & submit per instansi (BPS 28.378 / 9.191) | data 4 Des 11.00 WIB; terbit 6 Des | 2026-12-06 | Sedang | Agregat (mengutip unggahan BKN di X) | Teks artikel keliru menyebut submit 97.788 (itu angka Kemenhut) dan salah menyebut "data BPS" |
| 8 | formasi-cpns.web.id | https://formasi-cpns.web.id/summary-cpns-2026 | Rekap per instansi | data 4 Des | 2026-12-06 | Rendah | Pihak ketiga (mengutip IG BKN) | Header dan isi memuat tanggal yang bertentangan |
| 9 | Portolabs | https://portolabs.id/app/blog/jumlah-pelamar-cpns-2026 | Rekap nasional; rasio hitungan sendiri | data 1 Des | 2026-12-06 | Rendah | Pihak ketiga | Submit 65.389, berbeda dengan Databoks 65.398 |
| 10 | Hasil integrasi SKD-SKB BPS 2024 | https://casn.bps.go.id/assets/docs/cpns/Lampiran-1-Ringkasan-Hasil-Integrasi-Nilai-SKD-dan-SKB-CPNS-BPS-TA-2024.pdf | Nilai SKD/SKB per formasi | Jan 2025 | 2026-12-06 12:02 | Tinggi | Aktual (historis) | Bukan formasi Prakom; dipakai sebagai benchmark saja |
| 11 | Pengumuman hasil administrasi & SKD BPS 2024 | https://casn.bps.go.id/assets/docs/B-15-Pengumuman-Seleksi-Administrasi-Pasca-Sanggah-CPNS-BPS-TA-2024.pdf · https://casn.bps.go.id/assets/docs/cpns/Pengumuman-Hasil-SKD-dan-Pelaksanaan-SKB-CPNS-BPS-TA-2024.pdf | Pola publikasi BPS | Sep & Nov 2024 | 2026-12-06 | Tinggi | Aktual (historis) | Mengonfirmasi BPS memublikasikan lampiran per formasi dan kode P/L, P, TL, TH |
| 12 | Media sosial BKN (X @BKNgoid, IG @bkngoidofficial) | https://twitter.com/BKNgoid · https://www.instagram.com/BKNgoidofficial | Rekap harian per instansi | berkala | tidak di-scrape | Tinggi (sumber asli rekap) | Agregat | Tanpa rincian formasi; tidak di-scrape (ToS platform), dicatat manual |

**OSINT (Tier 3):** pencarian di media dan agregator tidak menemukan satu pun angka pelamar spesifik Prakom BPS Aceh, baik
untuk 2026 maupun 2024. Klaim di grup atau media sosial yang menyebut "jumlah pelamar Prakom Aceh" sebelum Januari 2027
**tidak mungkin berasal dari data resmi publik** dan perlu diperlakukan sebagai [KOMUNITAS] dengan kepercayaan rendah.

---

## 3. Apakah data spesifik Prakom BPS Aceh tersedia secara publik?

| Pertanyaan | Tersedia publik sekarang? | Kapan/di mana tersedia | Bukti |
|---|---|---|---|
| 1. Berapa yang memilih formasi | **Tidak** | Tidak ada jadwal publikasi | API SSCASN tanpa field pelamar (§4); rekap BKN hanya per instansi |
| 2. Berapa yang submit | **Tidak** | Tidak ada jadwal publikasi | idem |
| 3. Berapa yang memenuhi syarat administrasi | Belum | **5–8 Jan 2027** (pasca sanggah 14–16 Jan) | Pengumuman BPS Tabel 4; pola 2024 (B-15/02300/KP.111/2024) |
| 4. Berapa yang mengikuti SKD | Belum | **1–7 Mar 2027** (kode TH di lampiran) | Pola 2024 (B-144/02300/KP.111/2024, kode TH) |
| 5. Berapa yang lolos ke SKB | Belum | **1–7 Mar 2027** (kode P/L; maks 33 umum) | Pengumuman 2026 bag. VIII.3 |
| 6. Posisi persaingan | Sebagian | Kuota & aturan: **sekarang**. Rasio: estimasi sampai Jan 2027 | §7, §8 |
| 7. Perkembangan dari waktu ke waktu | Hanya agregat BPS | Rekap BKN di X/IG (tidak rutin) | §7 |

**Catatan konteks penting:**
- Pada siklus CPNS 2024, **BPS tidak membuka formasi Prakom maupun Statistisi** (hanya Penyuluh Hukum, Arsiparis, Pranata SDM,
  Pranata Humas, Pranata Keuangan APBN, Asesor SDM, Auditor, dan lain-lain; total 408 kursi). Karena itu tidak ada data
  historis langsung "Prakom BPS" dari 2024.
- Portal SSCASN 2024 dilaporkan menampilkan kolom "Jumlah Pelamar" per formasi (klaim Portolabs dan detikEdu). Endpoint lama
  `api-sscasn.bkn.go.id/2024/portal/spf` kini mengembalikan **404**, dan portal 2026 (situs Astro baru) tidak menampilkan
  kolom tersebut. Kemungkinan kolom seperti itu ditambahkan kembali setelah tahap administrasi, sehingga collector mendeteksi
  field baru secara otomatis (§9).
- PDF hasil SKD dan integrasi BKN 2024 di `bkn.go.id/unggahan/...` kini **404**. Dokumen historis bisa hilang, jadi sistem
  mengarsipkan salinan beserta hash SHA-256.

---

## 4. Technical investigation SSCASN/BKN

**Metode:** unduh HTML publik → identifikasi bundle JS (Astro islands) → baca kode `fetch()` → panggil endpoint yang sama
**satu kali**, dengan header Origin/Referer yang sama seperti browser. Tidak ada login, token, brute-force path, ataupun
request yang mengubah data.

1. `https://sscasn.bkn.go.id/daftar-formasi/` memuat komponen `/_astro/DaftarFormasi.C-AU4ZtS.js`.
2. Di dalam bundle tersebut terdapat:
   ```js
   var H=`https://api-rekrutmen.bkn.go.id`, he=`${H}/portal/api/event`, U=`${H}/portal/api/spf`, ge=9e5 /* cache 15 menit */
   ... fetch(`${U}/${encodeURIComponent(eventId)}`)
   ```
3. Frontend menyimpan data di IndexedDB (`portal-sscasn`, kunci `formasi-cache:<event_id>`) selama 15 menit.
4. Bundle lain (`Hero`, `Alur`, `Header`) **tidak** memuat endpoint statistik atau pelamar.
5. Respons API: gateway **Kong 3.9.3**, `access-control-allow-origin: https://sscasn.bkn.go.id`, gzip ±4,1 MB, JSON ±45 MB.
   Unduhan beberapa kali terputus (`Connection reset by peer`), sehingga collector mem-parse JSON terpotong secara streaming
   dan menandainya `complete=0`.
6. Tidak ditemukan dokumentasi API resmi. Endpoint ini **tidak terdokumentasi**, tetapi publik dan dipakai halaman resmi
   tanpa autentikasi. Bisa berubah sewaktu-waktu.
7. Filter instansi, jabatan, atau lokasi **tidak** tersedia di sisi server; frontend mengunduh seluruh event lalu memfilter di
   browser.

## 5. Endpoint publik terverifikasi

| Endpoint | Metode | Auth | Isi | Diverifikasi |
|---|---|---|---|---|
| `https://api-rekrutmen.bkn.go.id/portal/api/event` | GET | Tidak | 3 event: CASN Nasional 2026 (`01a1f6d0-b9de-7098-8ffc-ea929f5ad285`), Sekolah Rakyat 2026, Guru Agama Sekolah Rakyat 2026 | 2026-12-06 11:57 UTC, HTTP 200 |
| `https://api-rekrutmen.bkn.go.id/portal/api/spf/{event_id}` | GET | Tidak | Field: `id, event_id, nama_event, rekrutmen_id, instansi, jenis_pengadaan, jenis_formasi, periode, jabatan_kode, nama_jabatan, group_pendidikan, nama_pendidikan, lokasi_formasi, is_disabilitas, jumlah, usia_min, usia_max, jobdesc, penghasilan_min, penghasilan_max, is_butuh_str, persyaratan` | 2026-12-06 12:03 UTC, HTTP 200 |
| `https://api-sscasn.bkn.go.id/2024/portal/spf` | GET | — | **404 Not Found** (endpoint 2024 sudah tidak aktif) | 2026-12-06 |

**Tidak ada endpoint publik yang memuat jumlah pelamar, submit, atau kelulusan per formasi.**

## 6. Metode pengumpulan data yang legal

| Data | Metode | Frekuensi |
|---|---|---|
| Kuota & atribut formasi | `run.py collect`: GET API publik SSCASN, arsip baris BPS + hash, deteksi schema drift | Maksimal 1×/6 jam (frontend resmi sendiri 1×/15 menit) |
| Rekap pelamar per instansi | Catat manual dari unggahan resmi BKN (X/IG) atau media yang mengutipnya: `run.py add` | Setiap ada rilis |
| Lulus administrasi, hadir SKD, lulus SKD, peserta SKB | Unduh PDF resmi dari casn.bps.go.id → `run.py add-official FILE` (hitung baris, tanpa menyimpan nama) | Saat pengumuman (Jan & Mar 2027) |
| Angka agregat per formasi selama pendaftaran | Permohonan informasi publik ke PPID BPS/BKN (UU 14/2008) | Sekali, sekarang |

Tidak dilakukan: scraping media sosial (melanggar ToS), login dengan akun siapa pun, enumerasi path, atau pengambilan data
pribadi. Kamu boleh memeriksa **akunmu sendiri** di SSCASN untuk melihat apakah portal menampilkan informasi formasi
tambahan, tetapi jangan diotomasi.

## 7. Data aktual yang ditemukan

**Formasi target (API SSCASN, diambil 2026-12-06 12:03 UTC) [RESMI]**

| Field | UMUM | PENYANDANG DISABILITAS |
|---|---|---|
| id formasi | `34445891-8144-4a9c-9c27-51faff4d9067` | `e2b459ba-cf4c-4b29-90d6-07191fd21524` |
| lokasi_formasi | Provinsi Aceh | Provinsi Aceh |
| jumlah (kebutuhan) | **11** | **1** |
| is_disabilitas | 1 (disabilitas boleh juga melamar umum) | 1 |
| prodi | 38 prodi D-IV/S-1 (Informatika, SI, TI, Ilmu Komputer, Teknik Komputer, Teknik Elektro, Matematika, Statistika, Sains Data, Geodesi/Geomatika, DKV, Pendidikan TI/Komputer, dll.) | sama |
| usia | 18–35 | 18–35 |
| penghasilan | Rp6.791.100 – Rp9.414.528 | sama |

- Lampiran PDF memerinci **unit penempatan** per BPS kabupaten/kota (mis. Aceh Tengah, Aceh Barat, Aceh Besar, Bireuen,
  Aceh Utara, Gayo Lues, Aceh Tamiang, Aceh Jaya, Banda Aceh), umumnya 1 kursi per unit. Di SSCASN, semuanya tergabung dalam
  satu formasi "Provinsi Aceh", sehingga **persaingan terjadi di satu kolam berisi 11 kursi umum**. Mekanisme pembagian unit
  setelah kelulusan tidak dijelaskan dalam pengumuman, dan saya tidak mengasumsikannya.
- Secara nasional ada 283 kursi Prakom (243 umum, 34 disabilitas, 6 Putra/Putri Papua) dan 7.002 Statistisi; total BPS
  7.285. Jumlah kuota baris BPS di API (7.285) sama persis dengan pengumuman. ✔ (cross-check)
- Aceh berada di **peringkat 6 dari 35 lokasi** untuk kuota Prakom umum (BPS Pusat 20, Jatim 18, Jateng 17, Sumut 16,
  Jabar 13, Aceh 11 = Sulsel 11).
- **Overlap prodi Prakom–Statistisi hanya 6 dari 38** (Matematika, Statistika, Sains Data untuk D-IV/S-1). Artinya
  lulusan Informatika/SI/TI/Ilmu Komputer yang ingin masuk BPS **hanya bisa melalui Prakom**.

**Agregat (bukan Prakom Aceh)**

| Waktu data (WIB) | Cakupan | Memilih formasi | Submit | Sumber | Status |
|---|---|---|---|---|---|
| 1 Des 09.49 | Nasional | 297.061 | 65.398 / 65.389 ⚠ | Databoks / Portolabs | [MEDIA] / [KOMUNITAS] — **konflik 9 orang, keduanya disimpan** |
| 1 Des 09.49 | BPS | 4.991 | — | Databoks | [MEDIA] |
| 4 Des 11.00 | Nasional | 570.546 | 191.426 | CNBC; formasi-cpns.web.id | [MEDIA]/[KOMUNITAS] |
| 4 Des 11.00 | BPS | 28.378 | 9.191 | CNBC; formasi-cpns.web.id | [MEDIA] |

Pangsa BPS dari total nasional naik dari 1,68% menjadi 4,97% karena pengumuman BPS baru terbit 29–30 November.

**Benchmark 2024 (konteks, bukan prediksi) [RESMI, historis]:** nilai SKD terendah di antara peserta SKB per formasi BPS
2024 (115 formasi, 210 peserta terbaca): **median 374, IQR 357–394, maks 427**. Formasi tersebut kecil (1–8 kursi), jabatannya
berbeda, dan sebagian peserta memakai nilai SKD 2023. Skor tryout 405 berada di atas cutoff pada 90% formasi itu, tetapi
formasi Prakom Aceh kemungkinan jauh lebih padat.

## 8. Estimasi statistik

**Model** (`prakom/estimate.py`, parameter di `data/model_params.json`, Monte Carlo 20.000 simulasi, seed tetap):

```
pelamar_nasional_akhir = 570.546 + laju_harian(89.688) × sisa_hari(17,5) × surge          [surge ~ LN(P10 0,6; P90 2,0)]
pelamar_BPS_akhir      = nasional_akhir × 4,97% × rel_share                                 [rel_share ~ LN(0,9; 1,5)]
pelamar_Prakom_Aceh    = BPS_akhir × (12/7.285) × k                                         [k ~ LN(0,8; 5,0)]
umum → submit (U 0,65–0,90) → lulus adm (U 0,75–0,92) → hadir SKD (U 0,85–0,95) → lulus ambang batas (U 0,35–0,70) → SKB = min(33, lulus)
```

Ini pendekatan A+B+C dari permintaanmu: rasio terhadap kuota (pangsa kursi), perbandingan antaryurisdiksi/jabatan (faktor k),
dan analisis kualifikasi (overlap prodi sebagai dasar k > 1). Pendekatan D (Bayesian dengan data historis) **belum
dimungkinkan** karena tidak ada data historis Prakom BPS per formasi. Begitu angka lulus administrasi Januari 2027 masuk,
model otomatis mengganti tahap tersebut dengan angka aktual (efektif menjadi pembaruan posterior untuk tahap-tahap
berikutnya).

**Hasil (as-of data 4 Des 2026 11.00 WIB), formasi umum Prakom Aceh, dibulatkan ke 2 angka penting:**

| Metrik | Optimistis (P10, persaingan rendah) | Dasar (P50) | Pesimistis (P90) |
|---|---|---|---|
| Pelamar memilih formasi (umum + disabilitas) | 150 | 440 | 1.300 |
| Submit (umum) | 110 | 330 | 970 |
| Lulus administrasi | 95 | 280 | 800 |
| Hadir SKD | 85 | 250 | 720 |
| Lulus ambang batas SKD | 43 | 130 | 380 |
| Peserta SKB | 33 | 33 | 33 |
| Submit per kursi | 10 : 1 | 30 : 1 | 88 : 1 |
| Posisi yang perlu diraih untuk SKB | 39% teratas | 13% teratas | 5% teratas |

Interval kepercayaan = rentang P10–P90 (80%). Konteks: estimasi pelamar nasional akhir 1,5–3,7 juta; BPS 81–230 ribu.

**Asumsi dan keterbatasan utama**
- **k (minat per kursi Prakom Aceh relatif terhadap rata-rata BPS)** mendominasi ketidakpastian. Alasan k > 1: kolam lulusan
  IT besar dan hanya punya 283 kursi BPS. Alasan k < 1: Aceh punya 302 kursi BPS (4,1% nasional) dengan porsi penduduk yang
  lebih kecil. Nilai ini tidak dapat diidentifikasi dari data publik.
- Laju pendaftaran diekstrapolasi dari hanya **2 titik data nasional**. Setiap rekap BKN baru yang dimasukkan akan
  mempersempit rentang.
- Tingkat submit, administrasi, kehadiran, dan ambang batas adalah asumsi terbuka (lihat `_why` di file parameter), bukan
  hasil kalibrasi.
- Model tidak memodelkan distribusi skor, sehingga tidak bisa mengatakan "butuh skor X". Persentil di atas adalah posisi
  peringkat, bukan skor.

## 9. Arsitektur sistem monitoring

```
 Sumber                         Collector                     Validasi              Simpan              Analitik        Tampilan
 ─────────────────────────────  ───────────────────────────   ───────────────────   ─────────────────   ─────────────   ─────────────────
 API SSCASN (publik)       ──▶  collect_sscasn.py          ─┐  validate.py           SQLite              estimate.py     dashboard.py
   /portal/api/event             · ≤1x/6 jam, gzip, retry   │   · funnel monoton     · observations      · Monte Carlo   → out/dashboard.html
   /portal/api/spf/{id}          · parse JSON terpotong     ├─▶ · SKB ≤ 3×kuota   ─▶ · formation_snap. ─▶ · aktual       (aktual vs estimasi
                                 · schema-drift alert       │   · monoton waktu      · schema_events       menggantikan    dibedakan visual)
 Rekap BKN (X/IG, media)   ──▶  run.py add (manual+URL)  ──┤   · duplikat (hash)    · fetch_log           estimasi
 PDF BPS (adm/SKD/SKB)     ──▶  parse_bps_pdf.py         ──┤   · konflik antar-     · estimates
                                 · hitung baris, kode       │     sumber (tampil,
                                   P/L,P,TL,TH; tanpa nama  │     tidak dirata)
 Jawaban PPID              ──▶  run.py add (official)    ──┘   · anomali lonjakan
```

Setiap observasi menyimpan: `timestamp, retrieved_at, source_url, source_name, scope, institution, job_title, placement,
formation_type, quota, applicant_count, submitted_count, administrative_pass_count, skd_attendance_count, skd_pass_count,
skb_count, data_status, confidence_level, notes, record_hash`. Field yang tidak diketahui disimpan **NULL**.

## 10. Implementasi MVP

Lokasi: folder proyek ini. Hanya Python 3.9+ standard library; `pypdf` opsional untuk membaca PDF.

| File | Fungsi |
|---|---|
| `run.py` | CLI: `init, collect, add, parse-pdf, add-official, validate, estimate, dashboard, all` |
| `prakom/config.py` | Endpoint terverifikasi, kuota, jadwal, field yang dikenal |
| `prakom/db.py` | Skema SQLite + dedup hash |
| `prakom/collect_sscasn.py` | Collector API publik + deteksi schema drift |
| `prakom/parse_bps_pdf.py` | Penghitung peserta dari PDF resmi (diuji pada PDF BPS 2024: jumlah baris dan kode cocok) |
| `prakom/validate.py` | Konsistensi, monotonisitas, konflik, anomali |
| `prakom/estimate.py` + `data/model_params.json` | Model estimasi |
| `prakom/dashboard.py` | Generator dashboard statis |
| `data/raw/` | Arsip bukti: PDF resmi 2026 dan baris BPS dari API (dengan hash) |

Status uji (6 Des 2026): `init` memuat 10 observasi dan 1 snapshot (135 baris BPS, kuota 7.285, target 11+1);
`validate` menemukan 1 konflik (submit nasional 1 Des, 65.398 vs 65.389); parser PDF diuji pada lampiran integrasi BPS
2024 untuk Aceh (Pranata Humas: 3 baris, P/L 1, TH 2).

## 11. Dashboard

`out/dashboard.html` (dibangun ulang dengan `python3 run.py dashboard`) memuat:
- **Applicant intelligence:** funnel 6 tahap. Setiap tahap punya kartu AKTUAL (kosong sampai ada rilis resmi, lengkap
  dengan tanggal rilis yang diharapkan) dan kartu ESTIMASI (garis putus-putus, arsir, huruf miring, rentang P10–P90),
  ditambah rasio per kursi, persentil untuk SKB, 33 kursi SKB, dan bobot 40/60.
- **Monitoring:** grafik pelamar dan submit seluruh BPS dari waktu ke waktu, tabel perubahan, sumber dan status tiap titik.
- **Competition analysis:** kuota Prakom per provinsi (Aceh disorot) dan benchmark cutoff SKB 2024 dengan garis tryout 405
  dan target 450.
- **Validasi** (konflik dan schema drift), **sumber data** (status, kepercayaan, waktu data, waktu ambil), dan **asumsi model**.

## 12. Rekomendasi langkah selanjutnya

1. **Kirim permohonan PPID minggu ini** (draf siap). Waktu jawab menurut UU 14/2008 adalah maksimal 10 hari kerja (+7
   perpanjangan), jadi jawaban bisa datang sebelum penutupan 21 Desember.
2. **Catat setiap rekap BKN baru** (`run.py add`, scope `BPS_ALL` dan `NASIONAL`). Dengan 4–5 titik data, ekstrapolasi
   laju jauh lebih akurat. Jalankan `run.py all` setelahnya.
3. **5–8 Januari 2027:** unduh lampiran hasil administrasi dari casn.bps.go.id, lalu jalankan `run.py add-official FILE`.
   Ini adalah angka aktual pertama, dan rentang estimasi tahap berikutnya akan menyempit drastis.
4. **1–7 Maret 2027:** lakukan hal yang sama untuk hasil SKD. Hasilnya adalah angka hadir, lulus ambang batas, dan peserta
   SKB yang aktual, serta skor terendah peserta SKB (cutoff nyata).
5. Jalankan `run.py collect` sesekali (≤1×/hari sudah cukup) untuk mendeteksi bila BKN menambahkan field jumlah pelamar.
6. Dari sisi persaingan: dengan median ±250 peserta hadir dan 33 kursi SKB, targetmu adalah sekitar **13% teratas**
   (5% pada skenario pesimistis). Target 450 lebih aman daripada 405; benchmark 2024 menunjukkan cutoff SKB formasi kecil
   pun bisa mencapai 410–427.
