# IT Enterprise

Sumber: *Modul Pelatihan Fungsional Pranata Komputer Tingkat Ahli — Information Technology Enterprise*, Pusdiklat BPS 2022 (108 hlm.). Cakupannya: strategi TI, tren teknologi, Enterprise Architecture, kebijakan & tata kelola TI, keselarasan bisnis–TI, kinerja TI, serta pembiayaan & strategi operasional TI. **Prinsip utama di seluruh modul: keselarasan (alignment) bisnis dan TI.**

## 1. Strategi TI organisasi (hlm. 5–21)

- **Strategi** = bagaimana organisasi mencapai tujuan. **Strategi TI** = tujuan, prinsip, dan taktik pemanfaatan TI yang **diselaraskan dengan strategi bisnis**. Strategi TI menjadi acuan perencanaan, penganggaran, monitoring, dan evaluasi unit TI, dan disusun berdasarkan **Rencana Strategis TI** dengan melihat capaian periode sebelumnya.
- **VMOSA organisasi** (*Vision, Mission, Objectives/Goals, Strategies, Actions*) → referensi untuk **VMOS TI** (tanpa Actions).
- **4 komponen utama strategi TI:** **Enterprise Architecture, Tata Kelola TI, Manajemen Layanan TI, Organisasi (SDM) TI.**
- Komponen lengkap (8): VMOSA organisasi, VMOS TI, EA, Tata Kelola TI (mis. **COBIT**), Manajemen Layanan TI (mis. **ITIL, SDLC**), SDM/Organisasi TI, **Rencana Program & Roadmap TI (5 tahun)**, Rencana Belanja/Biaya TI.
- Interaksi kunci antarkomponen:
  - VMOSA → acuan VMOS TI, serta acuan **arsitektur bisnis & arsitektur layanan** di EA.
  - VMOS TI → elemen kunci fase **Visi Arsitektur**.
  - **Tata Kelola TI** menyediakan **prinsip, kebijakan, dan standar** sebagai acuan EA, ITSM, dan Organisasi TI.
  - Keempat komponen utama menghasilkan **gap analysis** → Rencana Program, Roadmap, Rencana Belanja TI.
- **Kerangka kerja penyusunan strategi TI: 7 tahap**

| # | Tahap | Inti |
|---|---|---|
| 1 | **Identify** | identifikasi VMOSA & arah kebijakan bisnis |
| 2 | **Align** | **memetakan VMOSA ke VMOS TI** (menjamin keselarasan) |
| 3 | **Define** | mendefinisikan VMOS TI |
| 4 | **Design & Analyze** | rancangan konseptual EA: as-is, target, gap, arsitektur transisi |
| 5 | **Operate** | menyusun **operating model**: tata kelola, kebijakan, standar & prosedur layanan, struktur organisasi TI |
| 6 | **Implement** | rencana program & roadmap → investasi/anggaran, manajemen proyek, prioritisasi |
| 7 | **Communicate** | sampaikan ke **IT Steering Committee**, *value delivery*, manajemen perubahan |

- **Menyusun strategi TI** mencakup: VMOS TI, kapabilitas strategis & visi arsitektur, prinsip TI, kapabilitas tata kelola, fungsi & organisasi TI, kebutuhan TI, **KPI TI yang selaras dengan KPI bisnis**, roadmap, prioritas, serta rencana implementasi **quick wins / menengah / panjang**.
- **Mengkaji strategi TI** = analisis & evaluasi sistematis untuk menemukan kekurangan, masalah, isu, manfaat, dan peluang berdasarkan best practice. Kajian **mempertimbangkan evaluasi pelaksanaan strategi sebelumnya** dan berakhir dengan **rekomendasi & prioritas perbaikan**.

## 2. Tren teknologi & dampak TI terhadap bisnis (hlm. 22–33)

- **Tren teknologi** = perkembangan teknologi yang pemanfaatannya terarah dan mudah diterima. Dua alasan pentingnya: **(1) meningkatkan visibilitas** kepada pengguna layanan; **(2) meningkatkan peluang ide & usaha baru.**
- Contoh: AI, ML, RPA, cloud, edge, quantum computing, VR/AR, blockchain, IoT, big data analytics, cyber security.
- **Tahapan kajian tren:** identifikasi & kajian pendekatan teknologi terkini → kajian penerapan/inisiatif saat ini → usulan opsi tren & pemanfaatannya → kajian **implikasi implementasi**. Implementasi ditujukan untuk meningkatkan *service capabilities, environment, experience, process, delivery*.
- **Analisis strategi bisnis yang berdampak pada strategi TI**: wajib bila ingin *continuous improvement*. Strategi bisnis harus **adaptif, agile, kolaboratif**. Tahapannya: identifikasi strategi/tujuan bisnis → keselarasan → model bisnis → konteks bisnis → kesenjangan → kebutuhan TI.
- **Analisis dampak TI terhadap perubahan strategi bisnis**: dampak sumber daya TI (biaya, aplikasi, data, infrastruktur, teknologi, SDM, regulasi), positif maupun negatif. **TI sebagai *enabler***. Pemicunya: Industri 4.0 dan Covid-19.
- *Digital service transformation* (contoh kasus Direktorat SIS) = transformasi layanan yang di-*enable* teknologi digital/AI/ML, didukung platform & ekosistem digital.

## 3. Enterprise Architecture (hlm. 34–52)

- **EA** = logika pengorganisasian proses bisnis & infrastruktur TI. EA menggambarkan **kondisi kini, kondisi target, dan rencana migrasi**. Tujuannya mendukung tujuan bisnis, **menghilangkan budaya silo**, dan mewujudkan *strategic business–IT alignment*.
- **Manfaat:** keputusan kondisi target (biaya, sumber daya, kesesuaian), dasar perencanaan, arsitektur proyek & project management, dasar **manajemen risiko**, panduan pengelolaan TI.
- **Framework EA:** Zachman, DoDAF, MODAF, ArchiMate, FEAF, **TOGAF**, EABOK, SABSA.
- **Komponen EA = Domain + Referensi.** *Referensi arsitektur* = komponen dasar baku yang menjadi acuan penyusunan domain.
- **7 domain:**

| Domain | Isi / catatan |
|---|---|
| **Visi** | fase inisiasi: ruang lingkup, stakeholder, visi arsitektur, persetujuan mulai |
| **Layanan** | layanan organisasi (publik); berelasi langsung dengan **visi, bisnis, data, aplikasi** (Perpres Arsitektur SPBE) |
| **Bisnis** | proses & fungsi bisnis, aktor, peran; harus selaras dengan layanan & visi |
| **Data** | tipe & sumber data sebagai input/output proses; **bukan merancang database fisik/logik** |
| **Aplikasi** | jenis sistem aplikasi sebagai grup logik kemampuan; **tidak merancang sistem dan tidak merujuk teknologi khusus** (aplikasi stabil, teknologinya berubah) |
| **Teknologi** | kandidat teknologi lewat **Technology Portfolio Catalog** (HW, SW, jaringan), untuk menjalankan aplikasi |
| **Keamanan** | kerahasiaan, keutuhan, ketersediaan, keaslian, *non-repudiation* atas data, aplikasi, infrastruktur |

- **Tahapan pengembangan EA:** **Persiapan/Preliminary** (scope, framework, tim, prinsip arsitektur) → **As-Is** (seluruh domain) → **Target** (pendekatan **benchmarking** & **brainstorming**) → **Analisis kesenjangan** (kaji → bandingkan pada level & domain yang sama → identifikasi → daftar → analisis sebab-akibat) → **Peta jalan/roadmap** (*workpackage* dari *solution architecture*; tujuan, aksi, struktur, waktu, biaya, sumber daya, indikator).
- **Kasus BPS** (silo antar 5 kedeputian) → arsitektur target: bisnis = **GSBPM** (dan GAMSO), data = **GSIM**, aplikasi = **SOA**, di atas **TOGAF 9.2**. Roadmapnya: rekayasa proses bisnis sesuai GSBPM, standardisasi data & metadata, integrasi aplikasi.

## 4. Kebijakan & tata kelola TI (hlm. 53–60)

- **Kebijakan** = konsep & asas pedoman tindakan. Berbeda dengan hukum: hukum memaksa/melarang, kebijakan menjadi pedoman tindakan yang paling mungkin memberi hasil yang diinginkan.
- **Kebijakan TI** = **standar TI yang menjadi kontrol & pedoman** untuk merencanakan, mengembangkan, menjalankan, dan memonitor TI. Kebijakan TI juga **menetapkan peran TI** (*pendukung/enabler/driver/transformer*).
- **Tata kelola TI** = proses **memantau & mengendalikan keputusan kapabilitas TI** untuk memastikan **value delivery** kepada pemangku kepentingan. Menurut Gartner: memastikan penggunaan TI yang **efektif dan efisien**. Tata kelola TI memastikan **investasi TI menghasilkan nilai** dan memitigasi risiko.
- Kebijakan TI **diturunkan ke tata kelola TI** per area (tata kelola data, aplikasi, e-learning, layanan TI).
- **Tahap menyusun kebijakan TI:** tujuan & cakupan → struktur & **RACI** → kebijakan → standar → prosedur → rencana implementasi.
- **Tahap menyusun tata kelola TI:** tujuan & cakupan → **prinsip** → struktur & RACI → **model operasi** → kebijakan → standar → prosedur → rencana implementasi → **aturan pelanggaran**.
- **Pengkajian** (kebijakan maupun tata kelola) = identifikasi → kaji/analisis → identifikasi perubahan → **rekomendasi perubahan**. Pengkajian adalah bentuk **perbaikan berkelanjutan**. Acuannya **COBIT 5**.
- Kerangka kerja tata kelola mencakup: prinsip; **model operasi** (kontrol & sumber daya tersentralisasi/desentralisasi); **matriks pengambilan keputusan** (siapa memutuskan & bertanggung jawab); strategi komunikasi; **level otoritas TI (skema RACI)**.

## 5. Keselarasan bisnis–TI & SAMM (hlm. 61–70)

- **Luftman (1993):** *alignment is the degree to which the strategy of IS/IT supports and is supported by the business strategy* (dua arah). **Luftman (2000):** menerapkan TI secara **tepat dan tepat waktu**, selaras dengan strategi, tujuan, dan kebutuhan bisnis.
- **4 domain pilihan strategis:** strategi bisnis, strategi TI, infrastruktur & proses organisasi, infrastruktur & proses TI.
- Model alignment: MIT90's, SAM, IAF, Generic, Unified, **SAMM**. **SAMM** (*Luftman's model*) paling populer karena mendefinisikan kriteria per atribut, menunjukkan level per atribut, dan dapat diintegrasikan dengan EA. SAMM adalah **pengembangan dari SAM**.
- **6 kriteria SAMM** (masing-masing punya 5 level):

| Kriteria | Fokus | Contoh atribut |
|---|---|---|
| **Communications** | bahasa & komunikasi yang jelas; *knowledge sharing* | understanding of business by IT, liaison effectiveness |
| **Competency/Value Measurements** | **ukuran kontribusi TI terhadap strategi bisnis** | SLA, balanced metrics, benchmarking |
| **Governance** | diskusi formal **prioritas & alokasi sumber daya TI** | steering committee, IT investment mgmt, budgetary control |
| **Partnership** | hubungan & kontribusi timbal balik bisnis–TI | business sponsor, shared goals/risk/rewards |
| **Scope & Architecture** | **dampak investasi TI baru terhadap proses bisnis** | architectural integration, transparency, flexibility |
| **Skills** | **meminimalkan dampak perubahan; aspek SDM** | change readiness, hiring & retention, cross-training |

- Diukur oleh tim TI & eksekutif bisnis dengan **skala Likert 1–5**:

| Level | Nama |
|---|---|
| 1 | Initial/Ad hoc (no alignment) |
| 2 | **Committed process** |
| 3 | **Established focused process** (fokus pada tujuan bisnis) |
| 4 | Improved/Managed process (**TI sebagai pencipta nilai**) |
| 5 | Optimized (complete alignment, terintegrasi penuh) |

- **Analisis kesenjangan keselarasan** = membandingkan **tingkat kematangan yang diharapkan dengan realisasi**. Referensi utamanya **hasil pengukuran keselarasan**.
- **Kasus BPS 2022:** rata-rata **2,7** (Committed). Tertinggi Communications 3,33; terendah Scope & Architecture 2,20.

## 6. Pengukuran & evaluasi kinerja TI (hlm. 72–85)

- Faktor kinerja TI: keselarasan strategis, penyampaian nilai, optimalisasi sumber daya, efektivitas biaya, fleksibilitas bisnis, kualifikasi staf.
- Pengukuran kinerja TI = menilai hasil **Renstra TI/ITSP** secara kualitatif & kuantitatif.
- **5 fokus/perspektif pengukuran:** **proses kinerja, kinerja keuangan, kesehatan organisasi, kepuasan pelanggan, proses pembelajaran.** Pada kasus Susenas: kesehatan organisasi = SDM pengguna TI; proses pembelajaran = pelatihan petugas.
- **5 komponen IT Governance (ITGI):** *strategic alignment, value delivery, risk management, resource management, performance measurement*.
- **ISACA:** pengukuran bergantung pada (1) **definisi tujuan kinerja yang jelas** dan (2) **metrik yang efektif**.
- **3 jenis metrik ITIL:**

| Metrik | Mengukur | Contoh |
|---|---|---|
| **Teknologi** | infrastruktur/peralatan | utilisasi CPU, storage, bandwidth, uptime |
| **Proses** | aspek spesifik proses; kepatuhan pengendalian intern | jumlah perubahan dibatalkan, rata-rata waktu respons insiden |
| **Layanan** | kinerja **end-to-end** (paling penting bagi manajemen) | survei kepuasan, biaya per transaksi, efisiensi layanan |

- **ISO** untuk pengukuran kinerja **tidak menentukan indikator spesifik**.
- **COBIT 5:** **17 enterprise goals** (dimensi **BSC**: keuangan, pelanggan, internal, pembelajaran & pertumbuhan), **37 proses**. Model kapabilitas proses berbasis **ISO/IEC 15504**. Proses tata kelola = **EDM** (*Evaluate, Direct, Monitor*); manajemen = **PBRM** (*Plan, Build, Run, Monitor*).
- **6 level kapabilitas proses:**

| Level | Nama | Atribut proses (PA) |
|---|---|---|
| 0 | Incomplete | – |
| 1 | Performed | PA 1.1 Process performance |
| 2 | Managed | PA 2.1 Performance mgmt, PA 2.2 Work product mgmt |
| 3 | Established | PA 3.1 Process definition, PA 3.2 Process deployment |
| 4 | Predictable | PA 4.1 Process measurement, PA 4.2 Process control |
| 5 | Optimizing | PA 5.1 Process innovation, PA 5.2 Process optimization |

- **Tahapan evaluasi kinerja TI:** tetapkan tujuan → tentukan ruang lingkup (mengikuti tujuan) → kumpulkan data (metrik/KPI) → analisis & nilai (bandingkan dengan review sebelumnya) → rekomendasi.
- **Metrik tidak boleh disalin dari organisasi lain**, karena tiap organisasi punya tujuan unik. Gunakan metrik umum (ITIL/COBIT) lalu petakan ke tujuan sendiri.

## 7. Rencana pembiayaan & strategi operasional TI (hlm. 86–95)

- **3 fungsi anggaran:** **perencanaan**, **pelaksanaan** (pedoman kerja), **pengawasan** (bandingkan realisasi dengan rencana, lalu koreksi).
- Komponen strategi bisnis: Vision, Mission, **Business Driver**, Objectives, Strategies, **CSF**, Business Area Plans.
- **Strategi SI vs strategi TI (Ward & Peppard):**

| Strategi | Fokus | Pertanyaan |
|---|---|---|
| Bisnis | arah & keputusan bisnis | *where is the business going and why* |
| **SI** | **business based, demand oriented, application focused** | ***what* is required** |
| **TI** | **activity based, supply oriented, technology focused** | ***how* it can be delivered** |

- **Tahap penyusunan anggaran:** pedoman anggaran (disiapkan beberapa bulan sebelum tahun anggaran) → persiapan (rapat bagian terkait) → penentuan (rapat semua pimpinan, pengesahan, distribusi).
- **Menyusun rencana pembiayaan TI** = anggaran **investasi TI + operasional rutin**, selaras dengan **rencana transformasi TI**: analisis kebutuhan → susun rencana → **analisis dampak** → **KAK** → dokumentasi.
- **KAK (Kerangka Acuan Kerja)**: apa, mengapa, siapa, kapan, di mana, bagaimana, dan berapa biaya, berisi latar belakang, tujuan, ruang lingkup, masukan, dan hasil yang diharapkan.
- **IT Strategic Plan (renstra TI / IT Master Plan / Blueprint)** berisi visi & misi, langkah strategis berkerangka waktu, program/aktivitas/output, dan budgeting. 7 langkah: outline strategi organisasi → definisikan strategi TI (visi, misi, tujuan, *IT core values*) → assessment kondisi saat ini (infrastruktur organisasi, HW/SW, proyek TI) → kondisi ideal → **gap analysis** → roadmap → **sosialisasi** (review **setiap 4 bulan**).
- Paradigma yang dituju: TI dari *supporting unit/cost* menjadi ***business driver***.

## Jebakan soal yang sering muncul
- **Align** = pemetaan VMOSA ke VMOS TI; **Define** = merumuskan VMOS TI.
- Arsitektur data dan aplikasi pada EA **tidak** merancang database atau sistem secara detail.
- **Competency/Value Measurements** = kontribusi/nilai TI; **Governance** = prioritas & alokasi sumber daya; **Scope & Architecture** = dampak investasi TI pada proses bisnis; **Skills** = dampak perubahan & SDM.
- Level 4 COBIT = **Predictable**; level 4 SAMM = **Improved/Managed**.
- Strategi **SI = what** (demand), strategi **TI = how** (supply).
