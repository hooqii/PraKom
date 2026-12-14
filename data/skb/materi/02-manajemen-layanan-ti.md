# Manajemen Layanan TI

Sumber: *Modul Pelatihan Fungsional Pranata Komputer Tingkat Ahli — Manajemen Layanan TI*, Pusdiklat BPS 2022 (90 hlm.). Kerangka acuan: **ITIL v3 service lifecycle** (disebut juga ITIL 4 *practices*). Modul membahas 4 fase: **Strategi → Desain → Transisi → Operasional** (CSI melingkupi semuanya).

## 1. Strategi Layanan TI (hlm. 4–21)

- **Strategi** = perencanaan tingkat tinggi/jangka panjang, menjelaskan *apa* dan *mengapa*. **Taktik** = cara spesifik menerapkan strategi.
- **Tujuan service strategy: merumuskan 4P**:

| P | Isi |
|---|---|
| **Perspective** | visi & misi layanan TI, tujuan & sasaran |
| **Position** | diferensiasi & target market |
| **Plans** | rencana layanan TI jangka panjang |
| **Patterns** | pola layanan |

- **Manfaat:** TI menjadi aset strategis; departemen TI berpikir sistematis & strategis; aktivitas TI terhubung dengan luaran pelanggan; pelanggan puas; cepat merespons perubahan.

### Service portfolio
**Daftar seluruh layanan TI jangka panjang: masa lalu, kini, dan masa depan**, plus komitmen/kontrak, status, layanan pihak ketiga, dan perubahan dari CSI. Disimpan di **SKMS (Service Knowledge Management System)**.

| Bagian | Isi | Contoh |
|---|---|---|
| **Service pipeline** | usulan, perencanaan, pengembangan (tahap strategy/design) | Windows 10 yang akan diterapkan |
| **Service catalogue** | layanan yang **berjalan** + yang **disetujui & siap dijalankan**. **Satu-satunya bagian yang terlihat pelanggan** | Windows 8 yang dipakai saat ini |
| **Retired services** | layanan yang sudah dihentikan; dicatat untuk antisipasi jika dipakai lagi | Windows XP, Windows 7 |

### 5 proses service strategy
1. **Strategy Management for IT Services**: menjadikan layanan TI aset strategis. Aktivitasnya: *analysis strategy* (SWOT: lingkungan internal/eksternal, tujuan strategis, target pasar) dan *merumuskan strategi* (4P; 8 langkah ITIL: target pasar → memahami pelanggan → kuantifikasi *business outcome* & value → kelompokkan/visualisasikan layanan → peluang pasar → definisikan layanan berbasis outcome → model layanan → unit & paket layanan).
2. **Demand Management**: memahami **pola permintaan** untuk mengantisipasi & memengaruhinya. 5 aktivitas:
   - identifikasi dokumen referensi prediksi (rencana bisnis, kalender akademik);
   - **User Profiles (UP)** berisi **Patterns of Business Activity (PBA)**;
   - manajemen permintaan berbasis aktivitas (kelompokkan PBA per UP, "siapa melakukan apa");
   - formulasi paket layanan: **PBA + financial analysis → usulan ke service portfolio**;
   - manajemen permintaan operasional: **taktik memengaruhi permintaan** (jadwal daftar ulang berbeda per fakultas, diskon di luar jam kantor).
3. **Financial Management**: memastikan penyedia mampu membiayai layanan. 3 aktivitas: **Budgeting, Accounting, Charging (opsional)**.
   - *Cost model*: **direct cost** (khusus satu layanan, mis. server khusus e-mail) vs **indirect cost** (dipakai bersama, mis. helpdesk); **capital cost** (jangka panjang, dibayar di muka, mis. server & jaringan) vs **operational cost** (harian: gaji, listrik, pemeliharaan). Analisis dapat dilakukan per departemen, kelompok pengguna, lokasi, atau jenis layanan.
   - **Business case** = dokumen justifikasi alasan & biaya; bagian utamanya **cost-benefit analysis**. Strukturnya: *Introduction, Methods & assumptions, Business impacts, Recommendations*. Ini **analisis keuangan/proposal bisnis, bukan proposal teknis.**
4. **Service Portfolio Management**: memutuskan layanan yang disediakan berdasarkan **investasi** (dari financial mgmt) dan **tujuan bisnis** (dari strategy mgmt), dengan analisis keuntungan dan risiko yang dapat diterima. Alurnya: **Define** (inventories, business case) → **Analyse** (value proposition, prioritization) → **Approve** (authorization) → **Charter** (communication, resource allocation).
5. **Business Relationship Management (BRM)**: membangun hubungan dengan pelanggan, memahami kebutuhan **utility & warranty**, mewakili penyedia, dan terlibat dalam portfolio & design coordination. Dijalankan oleh *Account Manager*.

## 2. Desain Layanan TI (hlm. 22–44)

- Tujuannya merancang **layanan baru dan perubahan/perbaikan yang signifikan**; tiap organisasi mendefinisikan sendiri apa yang dianggap signifikan. Desain dilakukan secara terstruktur, **iteratif, dan bertahap**, agar layanan **adaptif, bukan reaktif**.
- **5 aspek desain:** (1) layanan baru/diubah; (2) sistem & tools manajemen layanan (portfolio, katalog); (3) arsitektur teknologi & sistem manajemen; (4) proses yang dibutuhkan (peran, tanggung jawab, keahlian); (5) metode pengukuran & metrik.
- **Penilaian & manajemen risiko adalah persyaratan utama** di semua aktivitas desain. Selain itu: dokumentasi dan peran yang jelas.
- Proses desain meliputi katalog layanan, tingkat layanan, kapasitas, ketersediaan, **kontinuitas layanan TI**, **keamanan informasi**, dan penyedia.

### a. Manajemen katalog layanan
- Menyediakan **satu sumber informasi akurat** tentang layanan yang beroperasi/akan beroperasi.
- **Katalog layanan bisnis**: terlihat oleh pengguna; layanan dikaitkan dengan unit & proses bisnis. **Katalog layanan teknis**: komponen & konfigurasi pendukung; hanya diakses pihak tertentu.
- **KPI:** jumlah layanan dalam katalog; jumlah ketidaksesuaian katalog dengan kondisi nyata. **CSF:** katalog akurat; kesadaran pengguna bisnis; kesadaran TI terhadap teknologi pendukung.

### b. Manajemen tingkat layanan (SLM)
- Menyetujui & mendokumentasikan target dalam **SLA** dan **SLR**. Target didukung **OLA** (internal) atau **kontrak** (penyedia eksternal).
- **Jenis SLA:**

| Jenis | Cakupan |
|---|---|
| **Service-based** | 1 SLA untuk **1 layanan, semua pengguna** |
| **Customer-based** | 1 SLA untuk **1 kelompok pengguna, semua layanannya** |
| **Multi-level** | *Corporate* (umum, jarang diperbarui) → *Customer* → *Service* |

- Isi SLA antara lain deskripsi layanan, cakupan, waktu layanan, ketersediaan (%), kehandalan, dukungan pengguna, kontak & eskalasi, performa, waktu penyelesaian, kegunaan, manajemen perubahan, kontinuitas, keamanan, pencetakan, tanggung jawab, biaya, pelaporan & peninjauan, **glosarium**, lembar amandemen. (**Kontrak penyedia bukan isi SLA.**)
- Jangan hanya memakai persentase sebagai ukuran, terutama bila pengguna sedikit. SLA pertama dipilih menurut manfaat/dampak terbesar; target tidak terlalu rendah dan tidak terlalu tinggi.

### c. Manajemen kapasitas
- Kapasitas tersedia **sesuai kebutuhan bisnis sekarang & masa depan, tepat waktu, biaya efektif**, sesuai target SLA/OLA. Menjawab: komponen **apa** ditingkatkan, **kapan** (tidak terlalu cepat sehingga berlebih, tidak terlalu lambat sehingga kehilangan peluang), dan **berapa biayanya**.
- Aktivitasnya bisa **proaktif** (tren pemanfaatan untuk prediksi) atau **reaktif** (perbaikan masalah performa). Siklus iteratifnya: *monitoring → analysis → tuning → implementation*, dengan **CMIS**.

### d. Manajemen ketersediaan
- Ketersediaan **sesuai atau melebihi** kebutuhan/kesepakatan dengan biaya efektif. **Tidak mencakup BCM**; BCM didukung oleh **IT Service Continuity Management**.
- Prinsipnya antara lain: ketersediaan adalah inti kepuasan; makin proaktif makin baik; rancang sejak awal.
- **Metrik:**
  - **Availability (%)** = (AST − downtime) / AST × 100%
  - **Reliability**: MTBSI = waktu tersedia / jumlah gangguan; MTBF = (waktu tersedia − total downtime) / jumlah gangguan
  - **Maintainability**: MTRS = total downtime / jumlah gangguan
- **VBF (Vital Business Function)**: makin vital, makin tinggi ketersediaan & ketahanan yang dirancang. Komponennya: *high availability* (menutupi kegagalan dari pengguna), *fault tolerance* (terus beroperasi setelah komponen gagal), *continuous operation*, *continuous availability* (tanpa downtime).

### e. Manajemen penyedia
- Memaksimalkan nilai dari biaya penyedia; setiap penyedia punya **satu penanggung jawab** di organisasi.
- Pertimbangan memilih penyedia: kepentingan & dampak, risiko, biaya.
- Siklus kontrak: kebutuhan & business case → evaluasi & pengadaan → menetapkan → mengategorikan → mengelola performa → berakhir.
- Isi minimal kontrak: syarat & ketentuan dasar, definisi & cakupan layanan, standar layanan, rentang beban kerja, manajemen informasi, tanggung jawab & ketergantungan.

## 3. Transisi Layanan TI (hlm. 45–60)

Memastikan perubahan layanan berjalan efektif & efisien dengan risiko minimal. 6 proses:

### a. Perencanaan transisi & dukungan
Merencanakan & mengoordinasikan sumber daya (biaya, kualitas, waktu). Pertanyaan **7R**:

| R | Pertanyaan |
|---|---|
| **Raised** | siapa yang mengajukan? |
| **Reason** | apa alasannya? |
| **Return** | outcome apa yang diharapkan? |
| **Resources** | sumber daya apa yang dibutuhkan? |
| **Responsible** | siapa yang bertanggung jawab membangun, menguji, dan mengimplementasikan? |
| **Relationship** | apa keterkaitan dengan perubahan lain? |
| **Risks** | apa risikonya? |

Aktivitasnya: strategi transisi (tujuan, cakupan, kebijakan, framework, **entry & exit criteria**, **RACI**), persiapan (baseline/as-is), perencanaan & koordinasi, dukungan.

### b. Manajemen perubahan
Mengontrol semua perubahan dengan **gangguan minimum**. Alurnya: **Create & record RFC → Review RFC → Assess & evaluate (7R) → Authorize → Plan updates → Coordinate implementation → Review & close.**
- Perubahan berdampak besar atau berimplikasi finansial memerlukan **change proposal** yang disetujui **top management**. Perubahan berdampak kecil cukup diotorisasi **middle management**.
- Manajemen perubahan juga mengawasi agar semua perubahan diuji menyeluruh.

### c. Manajemen aset & konfigurasi (SACM)
Mengendalikan aset & **Configuration Item (CI)**: dokumen formal, perangkat keras, perangkat lunak. *RFC bukan CI.* Aktivitasnya:
1. *Management & planning*
2. **Identifikasi konfigurasi**: kriteria dan pemilihan CI
3. **Pengendalian konfigurasi**: kontrol & catatan perubahan CI (versi, lokasi, kepemilikan)
4. **Status accounting & reporting**: status CI & perubahannya
5. **Verifikasi & audit**: kesesuaian baseline terdokumentasi dengan kondisi aktual

### d. Manajemen rilis & penerapan
**Hanya komponen yang lulus pengujian yang dirilis**, untuk menjaga integritas produksi. Alurnya: rencana rilis → persiapan → build & test → **pengujian & piloting** → rencana penerapan → penerapan → **early life support** → review & close.

### e. Validasi, pengujian & evaluasi
Membuktikan secara objektif bahwa layanan **sesuai spesifikasi desain & kebutuhan bisnis (termasuk SLA)**. Alurnya: rencana & desain uji → verifikasi rencana → siapkan lingkungan → laksanakan → evaluasi *exit criteria* & laporan → evaluasi (kinerja aktual vs prediksi).

### f. Manajemen pengetahuan
Berbagi perspektif, ide, pengalaman, dan informasi di tempat & waktu yang tepat, sehingga **mengurangi kebutuhan mencari ulang pengetahuan**. Aktivitasnya: strategi, transfer, dan pengelolaan pengetahuan.

## 4. Operasional Layanan TI (hlm. 61–76)

### a. Event management
**Event** = perubahan status penting bagi layanan/CI, biasanya dikenali dari notifikasi monitoring.

| Jenis | Ciri | Contoh |
|---|---|---|
| **Exception** | error, perlu **segera** ditangani | server tak terjangkau, login password salah, malware terdeteksi |
| **Warning** | akan gagal jika dibiarkan, bersifat **proaktif** | memori 90%, aplikasi melambat, suhu data center tidak ideal |
| **Informational** | perubahan status, **disimpan untuk audit** | user login, folder dibuat, job scheduler berjalan, teknisi masuk DC |

### b. Incident management
- **Insiden** = interupsi tak terencana atau **penurunan kualitas** layanan. Tujuannya **memulihkan layanan normal secepat mungkin**.
- Praktiknya: **catat semua insiden**; *self-help* lewat knowledge base; **service desk = kontak pertama**; eskalasi ke technical/application support; tim sementara untuk insiden besar; **DRP** untuk kasus ekstrem.
- **7 langkah:** Identification → **Logging** (waktu tidak dapat diubah) → Categorization (menentukan tim teknis) → **Prioritization** → Diagnosis & investigation (service desk dulu, lalu eskalasi) → Resolution & recovery → **Closure** (dikonfirmasi oleh **service desk**, bukan tim teknis; status *Resolved* 2–3 hari lalu ditutup otomatis; survei kepuasan).
- Pemicu: monitoring & event management, telepon, e-mail/chat, web interface.
- **Prioritas = Dampak × Urgensi**. *Dampak* = dampak bisnis (finansial, produktivitas, reputasi, regulasi); *urgensi* = seberapa cepat harus diatasi.

| Urgensi \ Dampak | Low | Mid | High |
|---|---|---|---|
| **High** | 3 | 2 | 1 |
| **Mid** | 4 | 3 | 2 |
| **Low** | 5 | 4 | 3 |

Contoh modul: aplikasi keuangan mati **di akhir bulan** = dampak besar & sangat mendesak; **di pertengahan bulan** = dampak besar, kurang mendesak; e-mail pengguna VIP = dampak rendah, sangat mendesak; jaringan satu lantai mati = dampak sangat besar & mendesak.

### c. Problem management
- **Problem** = **penyebab atau penyebab potensial dari satu atau lebih insiden**. Insiden yang berulang menjadi problem.
- *Insiden = perbaikan (pemulihan cepat); problem = pencegahan (solusi permanen).*
- Istilahnya: **root cause**, **root-cause analysis**, **known error** (akar diketahui, solusi permanen belum ada), **KEDB** (known error + akar masalah + workaround; entri **dihapus** setelah solusi permanen diterapkan), **workaround** (solusi sementara; bisa menjadi final jika solusi permanen tidak ditemukan), **permanent solution**.
- **3 fase:** **Problem identification** (analisis tren insiden, deteksi duplikat) → **Problem control** (analisis, dokumentasi workaround & known error, cari akar & solusi; teknik: brainstorming, **5-Why**, **Ishikawa/fishbone** dengan 6M: *Material, Method, Machine, Mother nature, Measurement, Man*) → **Error control** (kelola known error di KEDB, evaluasi efektivitas workaround).

### d. Request management
- **Permintaan layanan** = permintaan aksi yang **sudah disepakati sebagai bagian normal** layanan (instal software, laptop, harddisk eksternal, UPS). **Bukan komplain kegagalan.**
- Harus **sudah didefinisikan di katalog layanan** dan disosialisasikan. Request harus dibedakan dari insiden.
- Praktik yang baik: cakupan jelas, alur sestandar mungkin (umumnya perlu persetujuan atasan), otomatisasi bila tidak perlu campur tangan manusia, katalog tersedia di portal.

## Jebakan soal yang sering muncul
- Hanya **service catalogue** yang terlihat pelanggan, sedangkan portfolio mencakup pipeline + catalogue + retired.
- Ketersediaan **tidak mencakup BCM**.
- **RFC bukan CI**; kontrak penyedia bukan isi SLA; "Read" bukan bagian dari 7R; "Error events" bukan kategori event.
- **Penutupan** tiket insiden dikonfirmasi oleh **service desk**.
- Known error **dihapus dari KEDB** setelah solusi permanen diterapkan.
- Usulan paket layanan ke portfolio = **PBA + financial analysis**.
