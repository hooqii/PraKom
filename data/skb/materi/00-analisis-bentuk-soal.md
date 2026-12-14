# Analisis Bentuk Soal SKB 2026

Hasil riset ulang **14 Desember 2026** atas ketentuan SKB CAT, materi pokok Pranata Komputer Ahli Pertama, dan pola soal, ditambah audit bank soal di aplikasi ini. Pakai halaman ini sebagai **peta**: apa yang sudah pasti, apa yang masih asumsi, dan bentuk soal apa yang perlu dilatih.

## 1. Batas klaim: baca dulu

- **Soal SKB CAT diambil dari bank soal BKN yang dirahasiakan.** Tidak ada pihak luar (termasuk aplikasi ini, bimbel, atau situs "bocoran") yang dapat menjamin soal yang sama persis akan muncul. Situs yang menjanjikan "soal asli SKB" patut dicurigai.
- Yang **dapat** diselaraskan adalah **format** (jumlah soal, waktu, penilaian), **cakupan materi**, **bentuk soal**, dan **tingkat kognitif**. Itulah tujuan paket dan materi di sini.
- Soal dari 4 modul Pusdiklat BPS punya **rujukan halaman**, sehingga kuncinya dapat Anda periksa sendiri. Soal suplemen (Infrastruktur TI, SI & Multimedia, regulasi) bersumber dari standar dan peraturan umum, bukan dari modul Anda.

## 2. Status informasi per 14 Des 2026

| Hal | Isi | Status |
|---|---|---|
| Metode & bobot | SKB dengan **CAT BKN**, bobot **60%** (SKD 40%) | **Resmi** (Pengumuman BPS B-2/02000/KP.100/2026) |
| Peserta SKB | maks. **3× kebutuhan** → 33 kursi formasi umum Aceh | **Resmi** (pengumuman yang sama) |
| Jadwal | SKB CAT **30 Mar–6 Apr 2027** | **Resmi** (Tabel 4 pengumuman BPS) |
| Jumlah soal & waktu | **100 soal / 90 menit** (80 soal bila materi dominan hitungan; 120 menit untuk disabilitas sensorik netra) | Dikutip **banyak media** dari KepmenPANRB 674/2026; naskah aslinya belum Anda verifikasi |
| Penilaian | **benar +5, salah/kosong 0** → maks. 500 | sama seperti di atas |
| Ambang batas SKB | tidak disebut di kutipan media untuk SKB (SKB dipakai untuk peringkat integrasi) | belum terverifikasi |
| Materi pokok 2026 per jabatan | **belum ditemukan** dokumen resminya (dilaporkan juga oleh jadiasn.id per 8 Des 2026) | **belum terbit** |
| Materi pokok acuan | 6 materi: **IT Enterprise, Manajemen Layanan TI, Pengelolaan Data, Manajemen Risiko TI, Infrastruktur TI, Sistem Informasi & Multimedia** | Surat MenPANRB **B/5457/M.SM.01.00/2024** (4 Nov 2024), dikutip pihak ketiga; PDF resminya di bkn.go.id tidak dapat diakses |
| Tes tambahan (psikotes/wawancara) | disebut satu artikel pihak ketiga untuk BPS, **tanpa** dokumen BPS. Jadwal di API SSCASN memuat slot *"Pelaksanaan SKB Tambahan/SKT non CAT"* **3–12 Apr 2027**, tetapi slot yang sama ada di **ke-23 instansi** event nasional (templat BKN) | **belum ada bukti** BPS memakai tes tambahan (pengumuman BPS 2026 hanya menyebut CAT). Kepastiannya ada di *Pengumuman Jadwal SKB* **24–29 Mar 2027** |

**Kesimpulan:** format CAT hampir pasti 100 soal / 90 menit / +5–0. Materi paling aman tetap **6 materi pokok 2024**, karena uraian tugas Prakom di SSCASN 2026 (*tata kelola & tata laksana TI, infrastruktur TI, SI & multimedia*) sama dengan ruang lingkup **PermenPAN-RB 32/2020**.

## 3. Peta kisi-kisi yang dipakai

| Bidang uraian tugas (SSCASN) | Materi pokok | Sumber belajar | Soal/paket |
|---|---|---|---|
| Tata kelola & tata laksana TI | IT Enterprise | Modul Pusdiklat (hlm.) + regulasi SPBE | 17 |
| | Manajemen Layanan TI | Modul Pusdiklat (ITIL) | 17 |
| | Pengelolaan Data | Modul Pusdiklat (DAMA) + SDI/PDP | 17 |
| | Manajemen Risiko TI | Modul Pusdiklat (PermenPAN-RB 5/2020) | 17 |
| Infrastruktur TI | Infrastruktur TI | Sub-materi **Infrastruktur TI** | 16 |
| Sistem informasi & multimedia | SI & Multimedia | Sub-materi **SI & Multimedia** | 16 |

Bobot per materi **tidak diumumkan**; 17/17/17/17/16/16 adalah asumsi "hampir rata". Sub-materi **Regulasi TI Pemerintah** bersifat lintas materi: soal regulasi bisa muncul di materi mana pun.

## 4. Bentuk soal yang perlu diantisipasi

| Bentuk | Ciri pertanyaan | Cara menjawab |
|---|---|---|
| **A. Konsep/definisi (C2)** | "yang dimaksud ... adalah", "fungsi ... adalah" | hafal istilah kunci; waspadai istilah yang mirip (insiden vs problem, RPO vs RTO) |
| **B. Kasus penerapan (C3)**: paling dominan | skenario singkat di instansi → "proses/tindakan/opsi yang tepat adalah" | cari **kata kunci pemicu** di skenario (mis. "berulang" → problem; "kekurangan SDM" → transfer; "kebutuhan berubah" → agile) |
| **C. Analisis/diagnosis (C4)** | beberapa data → simpulkan prioritas, akar masalah, atau pelanggaran | bandingkan semua data; jawaban biasanya yang **paling sesuai prinsip**, bukan yang paling cepat |
| **D. Hitungan ringan** | subnet, availability/MTRS, besaran risiko (matriks 5×5), RAID, ukuran berkas, kompleksitas siklomatik | rumus ada di sub-materi; target **≤ 60 detik** per soal |
| **E. Negasi** | "kecuali", "bukan", "tidak termasuk" | tandai kata negasinya; cari satu opsi yang **salah** |
| **F. Urutan tahapan** | "tahap setelah ... adalah", "urutan yang benar" | hafal alur: 7 tahap strategi TI, tahapan EA, 7 langkah insiden, siklus data DAMA, GSBPM |
| **G. Regulasi** | "menurut Perpres/PermenPAN-RB ..." | kenali **nomor–judul** dan 2–3 isi kunci tiap regulasi (lihat sub-materi Regulasi) |
| **H. Konteks BPS** | GSBPM, SDI (BPS pembina data statistik), sensus, CAPI | kaitkan konsep TI dengan proses bisnis statistik |

**Pola pengecoh yang sering dipakai:** (1) istilah dari kerangka lain yang mirip (COBIT vs ITIL vs SAMM); (2) tindakan yang "terdengar cepat" tetapi melanggar proses (menutup tiket sendiri, menyalin KPI instansi lain); (3) angka yang benar untuk rumus lain (lupa −2 pada host, lupa ÷8 pada ukuran berkas); (4) regulasi yang nomornya bertetangga (PermenPAN-RB 5/2020 vs 59/2020).

## 5. Audit bank soal aplikasi ini

Penghitungan heuristik pada 600 soal (kasus = stem bernarasi situasi; regulasi = menyebut atau merujuk peraturan):

| Paket | Kasus | Regulasi/konteks BPS | Level C2 · C3 · C4 | Panjang stem rata-rata |
|---|---|---|---|---|
| 1 | 41 | 7 | 34 · 59 · 7 | 144 karakter |
| 2 | 37 | 4 | 35 · 59 · 6 | 136 |
| 3 | 47 | 3 | 35 · 59 · 6 | 140 |
| 4 | 39 | 3 | 36 · 58 · 6 | 143 |
| 5 | 46 | 3 | 36 · 58 · 6 | 150 |
| **6 (format 2026)** | **71** | **10** | **11 · 80 · 9** | **187** |

Temuan sebelum pembaruan: (1) soal regulasi hampir tidak ada di 4 modul (0–1 soal per modul); (2) soal kasus di Infrastruktur TI dan SI & Multimedia jauh lebih sedikit daripada modul lain; (3) belum ada ringkasan materi untuk dua bidang suplemen. Pembaruan ini menambahkan **3 sub-materi** (Infrastruktur TI, SI & Multimedia, Regulasi) dan **Paket 6**.

## 6. Paket 6: format 2026

- **100 soal baru** (tidak ada di Paket 1–5), kisi-kisi sama **17/17/17/17/16/16**, sehingga skornya sebanding dengan paket lain.
- **±70% soal kasus**, ±10% regulasi/konteks BPS, ±10 soal hitungan, level C3–C4 mendominasi. Kerjakan Paket 6 **setelah** Paket 1–5 sebagai uji kesiapan paling mendekati bentuk HOTS.
- Setiap soal hitungan sudah dihitung ulang secara terprogram, dan semua soal sudah dicek kemiripannya terhadap 500 soal lama (tidak ada duplikat).
- Skor Paket 6 wajar sedikit lebih rendah dari Paket 1–5 karena proporsi C3–C4 lebih tinggi.

## 7. Strategi di ruang CAT

- Tempo **54 detik/soal**. Putaran 1: jawab yang yakin dan soal hitungan cepat; tandai **ragu-ragu**. Putaran 2: soal kasus panjang. Sisakan 5 menit untuk mengisi yang kosong.
- **Tidak ada nilai minus** → jangan ada soal kosong.
- Pada soal kasus, baca **kalimat tanya dulu**, lalu cari kata pemicu di narasi.
- Bila dua opsi sama-sama benar, pilih yang **paling sesuai prinsip/proses baku** (ITIL, PermenPAN-RB 5/2020, SPBE) daripada yang praktis tetapi melompati proses.

## 8. Yang perlu dipantau sampai Maret 2027

- Terbitnya **materi pokok SKB 2026** (situs BKN/SSCASN, surat MenPANRB). Bila ada materi baru di luar 6 materi di atas, tambahkan sub-materi.
- **Naskah KepmenPANRB 674/2026** di JDIH MenPANRB, untuk memastikan jumlah soal, waktu, dan aturan SKB.
- **Pengumuman hasil SKD BPS (1–7 Mar 2027)** dan **Pengumuman Jadwal SKB (24–29 Mar 2027)**: memuat ketentuan pelaksanaan SKB (lokasi, tata tertib, ada/tidaknya tes tambahan). Perubahan jadwal BPS di SSCASN dipantau otomatis tiap jam (lihat Dashboard).
