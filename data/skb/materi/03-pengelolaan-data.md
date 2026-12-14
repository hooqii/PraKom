# Pengelolaan Data

Sumber: *Modul Pelatihan Fungsional Pranata Komputer Tingkat Ahli — Pengelolaan Data*, Pusdiklat BPS 2022 (110 hlm.). Acuan utama: **DAMA-DMBOK 2nd ed.**, **COBIT Enabling Information**, **Connolly & Begg** (*Database Systems*), **Gould** (*Database Design and Implementation*), dan ISO/IEC 27001/27002/27005.

## 1. Strategi pengelolaan data (hlm. 6–11)

- **Manajemen data** = praktik menangani data **sebagai aset** agar dapat dipakai untuk keputusan. Manfaatnya: produktivitas, **penghematan biaya (hindari duplikasi)**, cepat merespons perubahan, akurasi keputusan.
- **Strategi data** menjawab data apa yang dibutuhkan, bagaimana didapat, bagaimana dikelola & dijaga keandalannya, dan bagaimana digunakan. Strategi ini harus **selaras dengan strategi TI dan strategi bisnis**.
- **Area pengetahuan DAMA & aktornya:**

| Area | Inti | Aktor |
|---|---|---|
| Arsitektur data | selaraskan teknologi dengan tujuan bisnis | arsitek data |
| Pemodelan data | entitas data yang bermakna | pemodel data, ilmuwan data |
| Administrasi database | **menjaga ketersediaan data** | DBA |
| Integrasi & interoperabilitas | menggabungkan data menjadi satu tampilan | arsitek/perekayasa data, **pengembang ETL** |
| Analisis data & BI | menarik wawasan | analis data/BI, ilmuwan data |
| Manajemen kualitas data | menjaga kualitas | perekayasa kualitas data |
| Keamanan data | mencegah akses tidak diinginkan | arsitek data, spesialis keamanan, DBA |
| Tata kelola data | penggunaan informasi yang konsisten & efisien | analis tata kelola data |

- **Langkah pengelolaan data:** selaraskan dengan sasaran bisnis → tentukan peran → pastikan aksesibilitas (izin per peran) → **dokumentasikan** setiap kegiatan.
- **Hasil perencanaan strategis:** (1) **Kerangka kerja manajemen data** (visi, kasus bisnis, prinsip, ukuran keberhasilan, CSF, risiko, model operasi); (2) **Pernyataan lingkup** (sasaran periode tertentu, **biasanya 3 tahun**, beserta aktornya); (3) **Peta jalan implementasi** (program, proyek, penugasan, ukuran keberhasilan, pencapaian).

## 2. Kebijakan, standar & prosedur data (hlm. 12–18)

| Dokumen | Isi | Hubungan |
|---|---|---|
| **Kebijakan data** | aturan, prinsip, pedoman (kualitas, akses, keamanan, privasi, penggunaan, peran, pemantauan kepatuhan) | **apa** yang boleh/tidak boleh dilakukan |
| **Standar data** | kesepakatan terdokumentasi tentang representasi, format, definisi, penataan, penandaan, transmisi, manipulasi, penggunaan, pengelolaan data | **aturan rinci bagaimana** melakukannya (standar penamaan, pemodelan, arsitektur) |
| **Prosedur** | metode, teknik, langkah terdokumentasi untuk aktivitas spesifik; menangkap pengetahuan eksplisit | aktivitas, peran, input/output |

- Langkah menyusun kebijakan: komunikasikan nilai tata kelola data → **bentuk Tim Tata Kelola Data** → tetapkan peran (**bagan RACI**: Responsible, Accountable, Consulted, Informed) → harapan pemangku kepentingan → rancang & minta tinjauan → komunikasikan → **metrik kinerja & pemantauan kepatuhan** → tinjau kinerja → jaga agar tetap mutakhir.
- Faktor yang dipertimbangkan: tujuan, SDM (RACI), **inventarisasi data**, manajemen konten, manajemen catatan (buat–pelihara–hapus), kualitas, akses, keamanan (termasuk penilaian risiko dan **informasi pengenal sumber data**, mis. nama responden).
- **Standar data** memungkinkan penggunaan ulang elemen data & metadata, sehingga **mengurangi redundansi**, meningkatkan keandalan, dan menurunkan biaya.
- **Metadata** = **data tentang data** untuk mengklasifikasikan, mengatur, melabeli, dan memahami data, sehingga data mudah ditemukan, digunakan, dan dipakai ulang. **Skema metadata** menetapkan elemen data & aturan penggunaannya. Langkah menyusun standar metadata: kaji best practice → dokumentasikan rekomendasi → analisis *adapt/adopt* → standar baku (format, struktur, penamaan, klasifikasi, atribut).
- Kasus integrasi sistem pelatihan dengan kepegawaian: ikuti **standar data yang sudah dimiliki** sistem kepegawaian, atau siapkan **metadata sebagai jembatan**.

## 3. Pengelolaan kebutuhan informasi (hlm. 19–31)

- **Siklus hidup data (DAMA-DMBOK), 7 fase:** **Plan → Design & Enable → Create/Obtain → Store/Maintain → Use → Enhance → Dispose of.** COBIT (siklus informasi): plan, design, build/acquire, use/operate, monitor, dispose.
- **Analisis kebutuhan informasi** (fase *plan*), 4 aktivitas: **identifikasi kebutuhan → cek ketersediaan → inventarisasi kandidat sumber → usulkan kegiatan pemenuhan.** Tujuannya menutup gap kebutuhan vs ketersediaan dengan mempertimbangkan cakupan, manfaat, dan sumber daya.
- **Validasi kebutuhan informasi** (karena sumber daya terbatas), 3 aktivitas berurutan: **susun prosedur pengujian validasi → evaluasi hasil pengujian prosedur → lakukan validasi.** Validasi membandingkan kebutuhan dengan tujuan/cakupan dan kriteria pada prosedur.
- **Pengumpulan informasi:** sesuaikan dengan **skala kebutuhan**. Langkahnya: kaji best practice → dokumentasikan cakupan → dokumentasikan poin wajib pada sumber → laksanakan pengumpulan.
- **Klasifikasi aset informasi** (berdasarkan nilai, kebutuhan, kerahasiaan, kerawanan). Contohnya: tertutup/terbatas/terbuka; rahasia/terbatas/internal/publik; sangat rahasia/rahasia/terbatas/publik.

| Kelas (contoh modul) | Contoh | Dampak bila bocor |
|---|---|---|
| Publik | brosur, situs publik, siaran pers | gangguan ringan |
| Terbatas | kebijakan, panduan kerja, memo internal, intranet | gangguan kinerja |
| Rahasia | IP address, password, rencana anggaran, data gaji & kinerja, data kesehatan pegawai; pihak ketiga wajib **NDA** | gangguan kegiatan, reputasi, privasi |
| Sangat rahasia | data strategis | **konsekuensi hukum**, hilang kepercayaan publik |

- Setelah klasifikasi dilakukan **pemetaan data pada infrastruktur jaringan**: lokasi data → metode pemilahan → pilah data yang dapat dibuka/dibagi vs dilindungi → laporan.

## 4. Arsitektur data & integrasi data (hlm. 32–41)

- Empat arsitektur utama EA: **bisnis, data, aplikasi, teknologi**. **Arsitektur data menjembatani strategi bisnis dengan teknologi** dan mencakup aliran **pengumpulan, penyimpanan, integrasi, perpindahan, distribusi**. Arsitektur data **tidak bisa dirancang tanpa melihat arsitektur bisnis**.
- Langkah arsitektur data: kaji domain data & domain terkait (bisnis, aplikasi, teknologi) → identifikasi jenis data dan cara dikumpulkan/diproses/disimpan/digunakan → atribut & parameter objek data → gambarkan objek & interaksinya → dokumentasi.
- **Integrasi data** = perpindahan/konsolidasi data **di dalam dan antar** repositori, aplikasi, dan organisasi (**internal maupun eksternal**). Tujuannya: data dalam format & periode yang dibutuhkan, konsolidasi fisik/virtual (**data hubs**), mendukung BI/analitik/master data. Alat yang umum dipakai: **ETL (Extract, Transform, Load)**.
- **Arsitektur integrasi data** merinci proses integrasi pada arsitektur data.
- Langkah integrasi: requirement gathering (kebutuhan, aturan keamanan, kebijakan) → identifikasi sumber potensial + **asesmen kualitas** (metadata, kualitas, cakupan, keberlangsungan) → keterkaitan antar sumber → **data profiling** (format, null/blank/default, invalid value, pola & kardinalitas, hubungan antar dataset) → **business rule untuk matching & merging** (*key* satu atau lebih kolom) → rancang solusi (teknik, teknologi, orkestrasi, frekuensi, kebijakan, keamanan).
- **Arsitektur teknologi data** = hubungan komponen aplikasi dengan HW/SW; menggambarkan **lingkungan deployment** (concurrent user, reliability, availability; *hardware & network sizing*). Pemilihan teknologi mempertimbangkan ukuran data, query workload, response time, komputasi, tipe data, **read/write ratio**, ingest rate. Contoh: konfigurasi **high availability RDBMS** (server utama & sekunder). **Tidak harus selalu teknologi baru**: kadang cukup mengoptimalkan yang ada.

## 5. Implementasi pengelolaan data (hlm. 42–48)

- **Rencana layanan pengelolaan data** = studi kelayakan: kajian lengkap + analisis kebutuhan (waktu, tenaga, biaya). Layanan dicatat dalam **katalog layanan** yang **mutakhir, lengkap, akurat, dan tersedia bagi personel berotorisasi**.
- **Alternatif solusi permasalahan**: inventarisasi masalah (dari **pengaduan pengguna, best practice, expert judgement**) → rancang skenario solusi. Solusi disimpan dalam **knowledge management** untuk menjamin SLA dan mengurangi pembentukan pengetahuan berulang.
- **Supervisi** = memeriksa kesesuaian pelaksanaan dengan **SOP** (sesuai surat tugas): identifikasi area → telaah SOP → periksa → laporan + surat tugas.
- **Sosialisasi**: ke instansi pemerintah, BUMN/BUMD, swasta, masyarakat; daring/luring; bahan berupa paparan, leaflet, pamflet.
- **Evaluasi**: menilai kinerja pengelolaan data dalam periode tertentu, menginventarisasi masalah, mencari peluang perbaikan proses bisnis. Dokumennya: pendahuluan → pembahasan → penutup (rekomendasi).

## 6. Model data, data mining, BI (hlm. 49–57)

- **Pemodelan data** = mengidentifikasi & mendokumentasikan relasi data agar selaras. Skemanya: relational, dimensional, object-oriented, fact-based, time-based, NoSQL. Model data menjadi dasar **Master Data Management** dan tata kelola data.
- **Komponen:** entity (kategori **who, what, when, where, why, how, measure**), relationship (+ **cardinality**), **foreign key** (relasi/ketergantungan, terutama di level physical), attribute.

| Kategori entitas | Contoh |
|---|---|
| Who | Employee, Student |
| What | Product, Service |
| When | Date, Month, Year |
| Where | Email address, URL |
| **Why** | **Order, Return, Complaint (kejadian/transaksi)** |
| **How** | **Contract, Invoice, Purchase Order (dokumentasi kejadian)** |
| Measure | Item count, Sales, Balance |

- **Model dimensional**: **fact table** (pengukuran, numerik) + **dimension table** (objek bisnis, kebanyakan teks).
- **Level model:** **conceptual** (dunia nyata, high level) → **logical** (atribut + **normalisasi**, untuk kebutuhan spesifik seperti aplikasi) → **physical** (siap diimplementasikan di RDBMS; dapat **didenormalisasi** demi performa query).
- **Data mining** = menemukan **pola tersembunyi/tak terduga** dengan ML, AI, dan statistik. Fungsi utamanya **deskriptif & prediktif**. Fungsi lain: characterization/discrimination, association, classification/prediction, cluster analysis, **outlier analysis (deteksi penipuan, kejadian langka)**, trend & evolution analysis.

| Metode | Algoritma (contoh) |
|---|---|
| Estimation/Forecasting | regresi linier, neural network, SVM, GLM |
| Classification | decision tree, naive Bayes, k-NN, LDA, regresi logistik |
| Clustering | K-Means, Fuzzy C-Means, K-Medoids |
| Association | FP-Growth, Apriori |

- Kriteria evaluasi model: **akurasi**, **kehandalan** (pola sama pada dataset berbeda), **kegunaan**.
- **BI** = (1) jenis analisis untuk insight baru; (2) teknologinya. Langkahnya: requirement (pengguna, konteks, kebutuhan informasi) → sumber data & **data preparation** (paling lama dibanding visualisasi) → kebutuhan teknologi backend → pemilihan BI tools → desain modul (indikator, visualisasi, filter).

| Dashboard | Pengguna/ciri |
|---|---|
| **Strategic** | pimpinan/C-level; progres sasaran per periode |
| **Operational** | **real time**, untuk tindakan segera |
| **Tactical** | **in-depth analysis**, data historis, pola/pemodelan |

## 7. Teknologi data (hlm. 59–64)

- Menyusun kebutuhan teknologi data: telaah ulang kebutuhan manajemen data (mis. data tak terstruktur, performa concurrent, integrasi **LDAP/AD**) → reviu teknologi saat ini (optimalkan atau ganti) → identifikasi jenis teknologi: **RDBMS, ETL tool, data warehouse, master data management, metadata management, BI tool**. Pilihannya beli lisensi atau bangun sendiri; on-cloud atau on-premise.
- Sumber masalah teknologi data: **keluhan pengguna, top management, audit, indikator kinerja**. Dokumentasinya: topik → masalah → penyebab → solusi → bukti perbaikan.
- **Evaluasi teknologi data** (berkala/ad hoc), aspeknya: **fungsi, performa, keamanan, availability**.
- **Pengadministrasian** = dokumentasi perencanaan kapasitas, instalasi, konfigurasi, monitoring kinerja, migrasi, keamanan, troubleshooting, backup-recovery.

## 8. Keamanan data (hlm. 65–76)

- **CIA Triad:** **Confidentiality** (hanya yang berhak), **Integrity** (utuh, tidak diubah ilegal), **Availability** (tersedia saat dibutuhkan).
- **UU 11/2008 ITE**: penyelenggara pelayanan publik wajib menyediakan sistem elektronik yang **andal & aman** mengacu **SNI ISO/IEC 27001:2009**.
- Solusinya **teknis** (kontrol keamanan berbasis risiko) dan **manajerial** (kebijakan, standar, prosedur).
  - **Kebijakan** = persyaratan **high-level**; **standar** = persyaratan **wajib** yang mendukung kebijakan; **prosedur** = langkah rinci, operasional, disusun internal.
- Acuan: **ISO/IEC 27001** (ISMS requirements), **27002** (code of practice), **27005** (risk management).
- **Kriteria kebijakan keamanan yang baik:** mudah dimengerti, dapat diterapkan, tegas, **proaktif** (memberi arahan, bukan hanya larangan), **bertahap**, **diplomatis & bijaksana** (hindari hukuman kaku).
- **Pengelolaan akses:** klasifikasi akun, aturan akun & password, siklus akun (daftar, review, autentikasi, ubah, hapus). Pengelolaan hak akses mencakup **segmentasi pengguna** (end-user, programmer, tester, sysadmin), **RBAC**, akses jaringan, dan **audit penggunaan hak akses**.
- **Analisis perilaku akses**: deteksi anomali (mis. biasa unduh 10 MB/hari tiba-tiba GB) → eskalasi; memakai log, analisis paket, ML, statistik.
- **4 domain keamanan repositori data (contoh kasus):** **otentikasi & otorisasi**, **isolasi jaringan** (mis. VPN), **perlindungan data** (enkripsi *at rest & in transit*, backup, hapus aman media), **audit** (log, sinkronisasi waktu).
- Contoh standar password: **minimal 8 karakter**, huruf besar+kecil, angka, karakter khusus; dilarang menulis password atau memakai *remember password*.
- Contoh prosedur otorisasi: hak akses **root/admin hanya untuk yang kompeten, pengalaman TI ≥ 3 tahun, disetujui minimal Eselon 2**; prinsip **least privilege**; akses pegawai mutasi dinonaktifkan **maks. 7 hari**; review hak akses **tiap 1 bulan**; pihak ketiga menandatangani **perjanjian kerahasiaan**.

## 9. Implementasi database (hlm. 77–86)

- **Data** = fakta; **informasi** = data yang telah diolah untuk keputusan.
- **File-based system** (tiap aplikasi mengelola datanya sendiri) kelemahannya: data terpisah/terisolasi, **duplikasi**, **ketergantungan data** (ubah struktur file berarti ubah aplikasi lain), format tidak kompatibel, kontrol/keamanan lemah. Solusinya **pendekatan database dengan DBMS**.
- **Database** = kumpulan data yang saling berhubungan, terorganisasi beserta deskripsinya, dan dapat **diakses bersama**.
- **Alur pengembangan database (Gould):** perancangan → analisis kebutuhan → **desain** → pengembangan → implementasi → perawatan (kembali ke awal).
- **Tahapan desain:** **conceptual** (**ERD**; tidak bergantung HW/SW) → **logical** (**normalisasi & validasi transaksi** → model relasional) → **physical** (tabel dasar, **indeks & organisasi file** untuk DBMS tertentu).
- **DBMS** = perangkat lunak untuk mendefinisikan, membuat, mengolah, dan mengontrol akses database; bahasanya **SQL**.
  - **DDL**: definisi tabel, atribut, relasi, domain, integritas, view, akses.
  - **DML**: **CRUD**.
- **Efisiensi database:** **arus transaksi (throughput)**, **waktu respons**, **disk storage**. Manfaat tuning: menghindari pengadaan HW tambahan, mengurangi konfigurasi HW, mempercepat respons & throughput. Komponen HW yang berpengaruh: memori, CPU, disk, jaringan.
- **Controlled vocabulary** → **taksonomi**: **flat** (daftar negara), **hierarchical** (benua → jalan), **polyhierarchy** (child punya > 1 parent), **facet** (atribut objek, mis. metadata), **network** (hierarchical + facet, mis. mesin rekomendasi).
- **Taksonomi/model data = asumsi dunia tertutup** (yang didefinisikan saja yang diketahui); **ontologi** dapat **menyimpulkan** relasi yang tidak dinyatakan eksplisit.

## 10. Pemeliharaan database (hlm. 87–95)

- **Backup** = salinan periodik database + log file ke media offline. **Recovery** = mengembalikan ke kondisi benar & konsisten.
- **Aktivitas pemeliharaan (DAMA):**

| Aktivitas | Inti |
|---|---|
| **Pengarsipan** | pindah data ke penyimpanan tidak langsung; **dapat dikembalikan** |
| Proyeksi kapasitas | ukuran/tipe media, laju data masuk & dihapus |
| **CDC** | deteksi perubahan; replikasi cukup kirim **data yang berubah** |
| **Purging** | **hapus total, tidak dapat dikembalikan** |
| Replikasi | data sama di beberapa media |
| **Resiliency** & recovery | toleransi terhadap kegagalan; recovery otomatis |
| **Retensi** | berapa lama data disimpan; **bagian physical design**; bisa berimplikasi hukum |

- **Jenis kegagalan:** **transaksi**; **sistem** (HW/OS: data yang sedang diproses hilang, data tersimpan **tidak** hilang); **media** (disk rusak).
- **Fasilitas DBMS:** backup (**full** atau **incremental**, tanpa menghentikan sistem), **log file/jurnal** (jenis transaksi, data, **nilai sebelum & sesudah**, checkpoint record), **checkpoint** (titik sinkronisasi database dan log, sehingga recovery lebih ringan).
- **Teknik recovery:**

| Teknik | Cara | Implikasi |
|---|---|---|
| **Deferred update** | ditulis ke DB **setelah commit** | gagal sebelum commit berarti **tidak perlu undo**; perlu **redo** |
| **Immediate update** | ditulis **sebelum commit** | perlu **undo** (transaksi belum commit) dan **redo** |
| **Shadow paging** | tabel halaman **current & shadow** | shadow tidak diubah, dipakai untuk pemulihan |

- **Replikasi:** **mirroring** (langsung ke sekunder via **two-phase commit**, mahal, untuk transaksi tinggi) vs **log shipping** (sekunder menerapkan salinan log **berkala**, lebih murah).

## Jebakan soal yang sering muncul
- Kebijakan = *apa*; standar = *bagaimana rinci*; prosedur = *langkah*.
- Arsip **dapat dikembalikan**; purging **tidak**.
- Logical model = **normalisasi**; physical = **denormalisasi** (bila perlu demi performa), indeks, dan organisasi file.
- Deferred update **tidak perlu undo**; immediate update **perlu undo & redo**.
- Integrasi data mencakup **internal dan eksternal**; alatnya **ETL**.
- Operational dashboard = real time; tactical = analisis mendalam historis; strategic = C-level.
