# Regulasi TI Pemerintah & Konteks BPS

Sumber: **suplemen lintas modul.** Ringkasan regulasi yang paling relevan dengan uraian tugas Prakom dan dengan BPS sebagai instansi statistik. Soal SKB jabatan fungsional lazim memuat **regulasi jabatan dan regulasi sektor**, sedangkan bank soal di folder modul hampir tidak menyentuhnya. Teks lengkapnya ada di **JDIH** (peraturan.bpk.go.id, jdih.menpan.go.id). Bagian bertanda *(cek JDIH)* adalah rincian yang sebaiknya Anda baca sendiri pada naskah aslinya sebelum ujian.

## 1. SPBE: Perpres 95/2018

- **SPBE** = penyelenggaraan pemerintahan yang **memanfaatkan TIK untuk memberikan layanan kepada pengguna SPBE**.
- **7 prinsip:** **efektivitas, keterpaduan, kesinambungan, efisiensi, akuntabilitas, interoperabilitas, keamanan.**
- **Tata kelola SPBE** meliputi: **Rencana Induk SPBE Nasional, Arsitektur SPBE, Peta Rencana SPBE**, rencana & anggaran, proses bisnis, **data & informasi**, **infrastruktur SPBE**, **aplikasi SPBE**, **keamanan SPBE**, dan **layanan SPBE**.
- **Layanan SPBE:** (1) **layanan administrasi pemerintahan berbasis elektronik** (perencanaan, penganggaran, keuangan, pengadaan, kepegawaian, kearsipan, pengelolaan BMN, pengawasan, akuntabilitas kinerja, dll.) dan (2) **layanan publik berbasis elektronik**.
- **Aplikasi SPBE:**

| Jenis | Pengertian | Contoh |
|---|---|---|
| **Aplikasi Umum** | **sama, standar, dan digunakan bersama (bagi pakai)** oleh instansi pusat dan/atau pemda | aplikasi naskah dinas, kepegawaian, perencanaan & penganggaran |
| **Aplikasi Khusus** | dibangun untuk **kebutuhan khusus instansi** yang **bukan** kebutuhan instansi lain | aplikasi pengolahan sensus/survei di BPS |

  Instansi **wajib memakai Aplikasi Umum** bila sudah tersedia, dan tidak membangun aplikasi sejenis.
- **Infrastruktur SPBE nasional:** **Pusat Data Nasional, Jaringan Intra Pemerintah, Sistem Penghubung Layanan Pemerintah**.
- **8 manajemen SPBE:** manajemen **risiko**, **keamanan informasi**, **data**, **aset TIK**, **SDM**, **pengetahuan**, **perubahan**, dan **layanan SPBE**.
- **Audit TIK:** audit **infrastruktur**, **aplikasi**, dan **keamanan** SPBE.
- **Penyelenggara:** **Tim Koordinasi SPBE Nasional** diketuai **Menteri PANRB**. Di instansi ada **Koordinator SPBE** (pada BPS lazimnya pejabat tinggi yang membidangi TI/administrasi; *cek SK instansi*).

## 2. Arsitektur SPBE Nasional: Perpres 132/2022

- Arsitektur SPBE = kerangka dasar yang mendeskripsikan **integrasi proses bisnis, data & informasi, infrastruktur, aplikasi, dan keamanan SPBE** untuk menghasilkan layanan SPBE yang terintegrasi.
- **Domain arsitektur (6):** **Proses Bisnis · Data dan Informasi · Infrastruktur SPBE · Aplikasi SPBE · Keamanan SPBE · Layanan SPBE.** Masing-masing domain terdiri atas **referensi arsitektur** (klasifikasi baku) dan **domain arsitektur** (isi/gambaran).
- Instansi menyusun **Arsitektur SPBE Instansi** yang **mengacu pada Arsitektur SPBE Nasional**, lalu **Peta Rencana SPBE Instansi**.
- Kaitannya dengan modul IT Enterprise: domain EA modul (visi, layanan, bisnis, data, aplikasi, teknologi, keamanan) **paralel** dengan domain arsitektur SPBE.

## 3. Evaluasi SPBE: PermenPAN-RB 59/2020

- **Indeks SPBE** dinilai pada **4 domain**: **Kebijakan Internal SPBE · Tata Kelola SPBE · Manajemen SPBE · Layanan SPBE** (terurai menjadi aspek dan indikator; *cek JDIH* untuk jumlah dan bobot).
- **Tingkat kematangan/kapabilitas (5):** **1 Rintisan → 2 Terkelola → 3 Terdefinisi → 4 Terpadu & Terukur → 5 Optimum.**
- **Predikat indeks:**

| Indeks | Predikat |
|---|---|
| 4,2 – 5,0 | **Memuaskan** |
| 3,5 – < 4,2 | Sangat Baik |
| 2,6 – < 3,5 | Baik |
| 1,8 – < 2,6 | Cukup |
| < 1,8 | Kurang |

- Bedakan: **evaluasi SPBE = PermenPAN-RB 59/2020**, **manajemen risiko SPBE = PermenPAN-RB 5/2020** (dasar modul Manajemen Risiko TI).

## 4. Satu Data Indonesia: Perpres 39/2019

- Tujuan: data pemerintah yang **akurat, mutakhir, terpadu, dapat dipertanggungjawabkan, mudah diakses dan dibagipakaikan**.
- **4 prinsip SDI:** **(1) memenuhi standar data, (2) memiliki metadata, (3) memenuhi kaidah interoperabilitas, (4) menggunakan kode referensi dan/atau data induk.**
- **Peran:**

| Peran | Tugas |
|---|---|
| **Pembina Data** | menetapkan standar data, struktur metadata, dsb. **BPS = pembina data statistik**; **BIG = pembina data geospasial** |
| **Walidata** | unit instansi yang **mengumpulkan, memeriksa, mengelola data dari produsen data, dan menyebarluaskannya** |
| **Produsen Data** | unit instansi yang **menghasilkan data** |
| **Forum Satu Data** | wadah koordinasi (tingkat pusat dan daerah) |

- Penyebarluasan data melalui **Portal Satu Data Indonesia** (data.go.id).
- Kaitannya: **standar data** dan **metadata** di modul Pengelolaan Data adalah penerapan langsung prinsip SDI.

## 5. Statistik & proses bisnis BPS

- **UU 16/1997 tentang Statistik:** **statistik dasar** (pemanfaatannya luas, lintas sektor; **diselenggarakan BPS**) · **statistik sektoral** (oleh instansi pemerintah sesuai tugasnya) · **statistik khusus** (oleh masyarakat/lembaga). Penyelenggara wajib **menjaga kerahasiaan keterangan individu responden**.
- **Sensus BPS (10 tahunan):** **penduduk** (tahun berakhiran 0, SP2020), **pertanian** (berakhiran 3, ST2023), **ekonomi** (berakhiran 6, **SE2026**).
- **GSBPM v5.1 (8 fase):** **Specify Needs → Design → Build → Collect → Process → Analyse → Disseminate → Evaluate**, ditambah proses menyeluruh (*overarching*: manajemen kualitas & metadata). Contoh pemetaan: membangun aplikasi CAPI & menguji kuesioner elektronik = **Build**; *editing*, imputasi, penghitungan bobot = **Process**; rilis tabel di situs web = **Disseminate**.
- **GSIM** = model informasi statistik (standar data/metadata); **GAMSO** = model aktivitas organisasi statistik (melengkapi GSBPM dengan aktivitas korporat seperti manajemen TI & SDM).
- **Perka BPS 73/2016** (dipakai di modul MR): **6 prinsip tata kelola TI** BPS: manajemen, organisasi, data & informasi, aplikasi, teknologi, keamanan TI.

## 6. Pelindungan Data Pribadi: UU 27/2022

- **Data pribadi umum:** nama lengkap, jenis kelamin, kewarganegaraan, agama, status perkawinan, dan data yang **dikombinasikan untuk mengidentifikasi** seseorang.
- **Data pribadi spesifik:** **kesehatan, biometrik, genetika, catatan kejahatan, data anak, keuangan pribadi**, dan data lain sesuai peraturan.
- **Pihak:** **Subjek data** (orang yang datanya diproses) · **Pengendali data** (menentukan **tujuan dan kendali** pemrosesan; mis. instansi) · **Prosesor data** (memproses **atas nama** pengendali; mis. vendor *cloud*/pengembang).
- **Kegagalan pelindungan data pribadi:** pengendali wajib memberi **pemberitahuan tertulis paling lambat 3 × 24 jam** kepada **subjek data dan lembaga** (isi: data yang terungkap, kapan & bagaimana, upaya penanganan & pemulihan).
- **Pejabat/petugas pelindungan data pribadi (DPO)** wajib ditunjuk bila pemrosesan untuk **kepentingan pelayanan publik**, pemantauan sistematis berskala besar, atau pemrosesan berskala besar atas data spesifik/tindak pidana.
- **Prinsip pemrosesan** (ringkas): terbatas & spesifik, sah & transparan, sesuai tujuan, akurat, aman, dimusnahkan/dihapus setelah masa retensi berakhir, dapat dipertanggungjawabkan.
- **DPIA** (*penilaian dampak pelindungan data pribadi*) wajib untuk pemrosesan **berpotensi risiko tinggi** (mis. data spesifik, skala besar, teknologi baru, pencocokan/penggabungan data).

## 7. ITE & Penyelenggaraan Sistem Elektronik

- **UU 11/2008 (ITE)** diubah **UU 19/2016** dan **UU 1/2024**. Informasi/dokumen elektronik & hasil cetaknya adalah **alat bukti hukum yang sah**.
- **PP 71/2019 (PSTE):** **PSE lingkup publik** (instansi & pihak yang ditunjuk) vs **lingkup privat**. PSE lingkup publik wajib **mengelola, memproses, dan/atau menyimpan sistem & data elektronik di wilayah Indonesia**, kecuali teknologinya tidak tersedia di dalam negeri. PSE wajib menyelenggarakan sistem secara **andal, aman, dan bertanggung jawab**.
- **Tanda tangan elektronik tersertifikasi** (dengan sertifikat dari **PSrE** Indonesia, mis. BSrE BSSN untuk instansi) punya kekuatan hukum lebih kuat daripada yang tidak tersertifikasi.

## 8. Keamanan siber pemerintah

- **BSSN** = lembaga pemerintah di bidang keamanan siber & persandian. **Perpres 47/2023**: Strategi Keamanan Siber Nasional & **Manajemen Krisis Siber**.
- Instansi membentuk **tim tanggap insiden siber (CSIRT)** untuk menanggulangi insiden & berkoordinasi dengan BSSN.
- **Peraturan BSSN 4/2021**: pedoman **manajemen keamanan informasi SPBE** dan standar teknis & prosedur keamanan SPBE *(cek JDIH)*.
- Standar internasional pendamping: **ISO/IEC 27001** (SMKI), **27002** (kontrol), **27005** (risiko keamanan informasi). SMKI memakai siklus **PDCA**.

## 9. Jabatan Fungsional Pranata Komputer

- **PermenPAN-RB 32/2020** tentang JF Pranata Komputer: kategori **keterampilan** (Terampil, Mahir, Penyelia) dan **keahlian** (**Ahli Pertama**, Ahli Muda, Ahli Madya, Ahli Utama). Ruang lingkup kegiatannya: **tata kelola & tata laksana TI, infrastruktur TI, serta sistem informasi & multimedia** (sama dengan uraian tugas di SSCASN). **Instansi pembina: BPS.**
- **PermenPAN-RB 1/2023** tentang Jabatan Fungsional: angka kredit berbasis **predikat kinerja** tahunan, bukan lagi butir kegiatan. Koefisien tahunan jenjang ahli: **Ahli Pertama 12,5 · Ahli Muda 25 · Ahli Madya 37,5 · Ahli Utama 50** (dikalikan persentase predikat; *Baik* = 100%).
- **Ahli Pertama** fokus pada pelaksanaan teknis tingkat dasar keahlian: menyusun dokumen teknis, mengimplementasikan, mengoperasikan, dan memelihara komponen TI dengan arahan jenjang di atasnya.

## 10. Transformasi digital nasional

- **Perpres 82/2023**: percepatan **transformasi digital** dan **keterpaduan layanan digital nasional**. Menetapkan **layanan digital prioritas** (antara lain pendidikan, kesehatan, bantuan sosial, identitas digital, **Satu Data Indonesia**, pembayaran digital, portal layanan publik, layanan ASN) yang dibangun terpadu lintas instansi *(cek JDIH untuk daftar lengkap)*.
- Arah kebijakannya: **mengurangi aplikasi sejenis yang berdiri sendiri** dan beralih ke **aplikasi/platform terpadu** yang interoperabel.

## Jebakan soal yang sering muncul
- **Aplikasi Umum** = bagi pakai lintas instansi; **Aplikasi Khusus** = kebutuhan khas satu instansi. Bila Aplikasi Umum sudah ada, jangan membangun aplikasi sejenis.
- Infrastruktur SPBE nasional = **PDN + JIP + SPLP** (bukan "pusat data tiap instansi").
- Perpres **95/2018** = SPBE; **132/2022** = Arsitektur SPBE Nasional; **39/2019** = Satu Data; **82/2023** = transformasi digital; **47/2023** = keamanan siber nasional.
- PermenPAN-RB **5/2020** = manajemen **risiko** SPBE; **59/2020** = **evaluasi** SPBE; **32/2020** = JF Prakom; **1/2023** = JF umum (angka kredit).
- 4 prinsip SDI: **standar data, metadata, interoperabilitas, kode referensi/data induk** (bukan "data terbuka").
- **BPS = pembina data statistik**, bukan walidata seluruh instansi. Walidata = **pengumpul & penyebar** di instansinya; produsen = **penghasil**.
- PDP: lapor kegagalan dalam **3 × 24 jam**; vendor yang memproses atas nama instansi = **prosesor**, instansi = **pengendali**.
- GSBPM: membangun/menguji instrumen & aplikasi = **Build**, bukan Collect; editing/imputasi = **Process**, bukan Analyse.
