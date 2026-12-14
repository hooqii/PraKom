# Sistem Informasi & Multimedia

Sumber: **suplemen, bukan dari folder SKB_Materi.** Disusun dari rujukan umum rekayasa perangkat lunak (Pressman/Sommerville, Scrum Guide 2020, UML 2.x, ISO/IEC 25010:2011, OWASP, WCAG 2.1, ISO 9241-11), dasar multimedia digital, serta regulasi data (Perpres 39/2019, UU 27/2022). Bidang ini mencakup pengembangan **sistem informasi** dan produksi **multimedia**. Bentuk soalnya cenderung **memilih metode/teknik yang tepat untuk sebuah situasi**, ditambah **hitungan ukuran berkas**.

## 1. SDLC & model pengembangan

- **SDLC:** perencanaan → **analisis kebutuhan** → desain → implementasi (kode) → **pengujian** → deployment → **pemeliharaan**.

| Model | Cocok bila | Ciri |
|---|---|---|
| **Waterfall** | kebutuhan **jelas & stabil** | berurutan, dokumentasi kuat, perubahan mahal |
| **Prototyping** | pengguna **belum bisa merumuskan kebutuhan** | purwarupa dievaluasi pengguna lalu diperbaiki |
| **Spiral** | proyek besar **berisiko tinggi** | tiap putaran ada **analisis risiko** |
| **RAD** | waktu singkat, modul bisa dipisah | komponen dipakai ulang, tim paralel |
| **Agile/Scrum** | kebutuhan **sering berubah** | iteratif-inkremental, rilis bertahap |
| **V-Model** | butuh verifikasi ketat | tiap tahap desain berpasangan dengan tahap uji |

- **Scrum (Scrum Guide 2020):** peran **Product Owner** (memprioritaskan *product backlog*, memaksimalkan nilai), **Scrum Master** (fasilitator, menghilangkan hambatan), **Developers**. Event: **Sprint** (≤ 1 bulan), *Sprint Planning*, ***Daily Scrum* (15 menit)**, *Sprint Review* (demo hasil ke pemangku kepentingan), ***Sprint Retrospective*** (perbaikan cara kerja tim). Artefak: *Product Backlog*, *Sprint Backlog*, *Increment* (dengan *Definition of Done*).
- **Kanban**: alur visual, **batasi WIP** (*work in progress*), tanpa sprint tetap.
- **DevOps / CI-CD**: *continuous integration* (gabung & uji otomatis tiap perubahan), *continuous delivery/deployment*. **Version control (Git)**: *branch*, *merge*, *pull request* untuk *code review*.
- **Pemeliharaan perangkat lunak:** **korektif** (perbaiki bug) · **adaptif** (menyesuaikan lingkungan baru, mis. OS/regulasi) · **perfektif** (tambah/tingkatkan fitur, performa) · **preventif** (*refactoring* untuk mencegah masalah).

## 2. Rekayasa kebutuhan

- **Fungsional** = *apa* yang dilakukan sistem ("sistem dapat mengekspor tabel ke CSV"). **Non-fungsional** = *seberapa baik* (kinerja, keamanan, ketersediaan, usability: "halaman tampil < 3 detik untuk 500 pengguna serentak").
- **Elisitasi:** wawancara, kuesioner, observasi, **FGD/JAD**, studi dokumen, prototipe.
- **User story:** *Sebagai* \<peran\>, *saya ingin* \<fitur\>, *agar* \<manfaat\>, dengan **acceptance criteria**.
- **Prioritas MoSCoW:** *Must have · Should have · Could have · Won't have (this time)*.
- **Traceability matrix** menghubungkan kebutuhan dengan desain & kasus uji.

## 3. Pemodelan sistem

| Diagram | Menggambarkan |
|---|---|
| **Use case** | interaksi **aktor** dengan fungsi sistem (`include` = wajib, `extend` = opsional/kondisional) |
| **Activity** | alur kerja/proses bisnis, percabangan, paralel |
| **Sequence** | urutan **pesan antar-objek terhadap waktu** |
| **Class** | struktur statis: kelas, atribut, metode, relasi |
| **State machine** | perubahan **status** objek (mis. draf → diajukan → disetujui) |
| **Deployment** | penempatan komponen pada node fisik |

- **DFD:** **diagram konteks (level 0)** = satu proses + entitas eksternal; level 1, 2 merinci proses. Elemennya: entitas eksternal, proses, *data store*, aliran data.
- **ERD**: entitas, atribut, relasi & kardinalitas (1:1, 1:N, M:N; **M:N diimplementasikan dengan tabel penghubung**).
- **OOP:** *encapsulation* (sembunyikan data), *inheritance* (pewarisan), *polymorphism* (satu antarmuka banyak bentuk), *abstraction*.

## 4. Pengujian perangkat lunak

- **Tingkat:** **unit** → **integrasi** → **sistem** → **UAT** (*User Acceptance Test*, dilakukan **pengguna** untuk menerima sistem).
- **Black-box** (berdasarkan spesifikasi, tanpa melihat kode): **equivalence partitioning**, **boundary value analysis** (uji di tepi batas: untuk rentang 17–60 uji 16, 17, 60, 61), *decision table*.
- **White-box** (melihat struktur kode): *statement/branch coverage*; **kompleksitas siklomatik V(G) = E − N + 2** (= jumlah keputusan + 1) = jumlah minimal jalur independen yang perlu diuji.
- **Regression test** = memastikan perubahan tidak merusak fitur lama. **Smoke test** = uji cepat fungsi utama setelah build. **Load test** (beban normal–puncak) vs **stress test** (melampaui batas untuk mencari titik gagal).
- **ISO/IEC 25010:2011, 8 karakteristik kualitas produk:** *functional suitability, performance efficiency, compatibility, usability, reliability, security, maintainability, portability*.

## 5. Arsitektur aplikasi & integrasi

- **Monolitik** (satu unit deploy) vs **microservices** (layanan kecil independen, di-deploy terpisah, berkomunikasi lewat API). **SOA** = layanan yang dapat digunakan ulang lintas aplikasi (dipakai pada arsitektur target BPS di modul IT Enterprise).
- **REST API:** **GET** (baca), **POST** (buat), **PUT** (ganti), **PATCH** (ubah sebagian), **DELETE**. GET, PUT, dan DELETE bersifat **idempoten**; POST tidak.
- **Status HTTP:** **200** OK · **201** Created · **301** Moved · **400** Bad Request · **401** belum terautentikasi · **403** terautentikasi tetapi **tidak berhak** · **404** Not Found · **429** terlalu banyak permintaan · **500** galat server · **503** layanan tidak tersedia.
- Format pertukaran: **JSON** (ringan), XML. **API gateway**: autentikasi, *rate limiting*, routing. **Webhook**: server mengirim notifikasi saat ada kejadian. **Token OAuth 2.0 / JWT** untuk otorisasi API.
- Dalam SPBE, integrasi antarinstansi dilakukan lewat **Sistem Penghubung Layanan Pemerintah (SPLP)**, dengan prinsip **interoperabilitas**.

## 6. Basis data untuk aplikasi

- **Normalisasi:** **1NF** (nilai atomik, tanpa grup berulang) → **2NF** (tanpa ketergantungan **parsial** pada sebagian kunci komposit) → **3NF** (tanpa ketergantungan **transitif** antar-atribut non-kunci) → **BCNF** (setiap determinan adalah kunci kandidat).
- **ACID:** *Atomicity* (semua atau tidak sama sekali) · *Consistency* · *Isolation* (transaksi serentak tidak saling mengganggu) · ***Durability*** (yang sudah *commit* tetap ada walau sistem mati).
- **Indeks** mempercepat SELECT/WHERE/JOIN tetapi memperlambat INSERT/UPDATE. **OLTP** (transaksi harian, ternormalisasi) vs **OLAP** (analisis, *data warehouse*, skema bintang).
- **NoSQL:** *document* (MongoDB), *key-value* (Redis), *column-family* (Cassandra), *graph* (Neo4j).
- **SQL inti:** `SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... ORDER BY`. **WHERE** menyaring baris *sebelum* agregasi, **HAVING** menyaring *hasil agregasi*. `LEFT JOIN` mempertahankan semua baris tabel kiri.

## 7. Keamanan aplikasi

- **OWASP Top 10** (kategori yang sering diuji): **Broken Access Control** (mengakses data pengguna lain dengan mengganti ID di URL), **Cryptographic Failures**, **Injection** (SQL injection, dicegah dengan ***parameterized query / prepared statement***), *Insecure Design*, *Security Misconfiguration*, *Vulnerable & Outdated Components*, *Identification & Authentication Failures*, *Software & Data Integrity Failures*, *Security Logging & Monitoring Failures*, **SSRF**.
- **XSS** = skrip berbahaya disisipkan ke halaman (dicegah dengan ***output encoding*** dan CSP). **CSRF** = memaksa browser korban mengirim permintaan sah (dicegah dengan **token anti-CSRF**, cookie SameSite).
- **Password** disimpan sebagai **hash lambat + salt** (bcrypt, Argon2), **bukan** enkripsi yang dapat dibalik dan **bukan** MD5/SHA-1 polos.
- **Validasi input di sisi server** (validasi sisi klien hanya untuk kenyamanan). **Least privilege** untuk akun database aplikasi. **SAST** (analisis kode statis) vs **DAST** (menguji aplikasi yang berjalan). ***Security by design / privacy by design*** sejak tahap desain.

## 8. UI/UX & aksesibilitas

- **Usability (ISO 9241-11)** = **efektivitas, efisiensi, kepuasan** pada konteks penggunaan tertentu. Instrumen umum: **SUS** (*System Usability Scale*, 10 butir, skor 0–100; ±68 = rata-rata).
- **Heuristik Nielsen** (contoh): *visibility of system status*, kesesuaian dengan dunia nyata, kontrol & kebebasan pengguna (*undo*), konsistensi & standar, **pencegahan kesalahan**, *recognition rather than recall*, desain minimalis, pesan galat yang membantu.
- **WCAG 2.1, prinsip POUR:** **Perceivable** (teks alternatif gambar, takarir video, kontras warna, minimal **4,5:1** untuk teks normal level AA) · **Operable** (dapat dioperasikan dengan papan ketik) · **Understandable** · **Robust** (kompatibel dengan teknologi bantu, mis. pembaca layar).
- **Responsive design**: tata letak menyesuaikan ukuran layar (*mobile first*). **Wireframe** (kerangka) → **mockup** (visual) → **prototype** (dapat diklik).

## 9. Multimedia digital

- **Raster/bitmap** (piksel; foto; pecah bila diperbesar) vs **vektor** (rumus geometris; logo/ikon; tajam di skala apa pun; SVG, AI, EPS).
- **Kedalaman warna** n bit → **2ⁿ warna**: 8 bit = 256, 16 bit = 65.536, **24 bit ≈ 16,7 juta** (*true color*).
- **Model warna:** **RGB** aditif (layar) · **CMYK** subtraktif (**cetak**) · HSV/HSL (pemilihan warna). **DPI/PPI**: cetak umumnya **300 dpi**, layar ±72–96 ppi.
- **Format gambar:** **JPEG** (lossy, foto) · **PNG** (lossless, **mendukung transparansi**) · **GIF** (maks. **256 warna**, animasi sederhana) · **SVG** (vektor) · **WebP** (lossy/lossless, ringan untuk web) · TIFF (lossless, arsip/cetak).
- **Ukuran berkas tanpa kompresi:**
  - Gambar = lebar × tinggi × bit per piksel ÷ 8 byte. **1920 × 1080 × 24 bit ≈ 6,2 MB.**
  - Audio = *sample rate* × *bit depth* × kanal × durasi ÷ 8. **CD: 44.100 Hz × 16 bit × 2 kanal ≈ 176,4 KB/detik ≈ 10,6 MB/menit.**
  - Video/stream = *bitrate* × durasi ÷ 8. **5 Mbps × 10 menit = 375 MB.**
- **Audio:** **teorema Nyquist**: frekuensi sampling ≥ **2 × frekuensi tertinggi** (pendengaran ±20 kHz → 44,1 kHz). Format: **WAV** (tanpa kompresi), **FLAC** (lossless), **MP3/AAC** (lossy).
- **Video:** *frame rate* (24 fps film, 25/30 fps siaran, 60 fps gerak cepat); resolusi **720p (1280×720)**, **1080p (1920×1080)**, **4K UHD (3840×2160)**; rasio **16:9**. **Codec** (pengode: H.264/AVC, H.265/HEVC, AV1) ≠ **container** (wadah: MP4, MKV, MOV). H.265 menghemat ±50% bitrate dibanding H.264 pada kualitas setara.
- **Kompresi:** **lossless** (data asli dapat dipulihkan utuh: ZIP, PNG, FLAC) vs **lossy** (membuang detail yang kurang terlihat/terdengar: JPEG, MP3, H.264).
- **Streaming:** ***adaptive bitrate*** (HLS, MPEG-DASH) menurunkan/menaikkan kualitas sesuai bandwidth penonton; **CDN** mendekatkan konten ke pengguna.
- **Produksi multimedia:** **pra-produksi** (konsep, naskah, **storyboard**, jadwal & anggaran) → **produksi** (rekam/ambil gambar, buat aset) → **pascaproduksi** (*editing*, *color grading*, *mixing* audio, takarir, *rendering/export*). **Infografis statistik**: satu pesan utama, data akurat & bersumber, hierarki visual jelas.

## 10. Data, privasi & konteks BPS

- **Satu Data Indonesia (Perpres 39/2019)** berlaku juga untuk aplikasi: data mengikuti **standar data**, punya **metadata**, **interoperabel**, dan memakai **kode referensi/data induk**. Contoh: kode wilayah administrasi yang sama di semua aplikasi.
- **Data terbuka**: format **dapat dibaca mesin** (CSV/JSON/API), berlisensi terbuka, disertai metadata. PDF hasil pindai **bukan** format data terbuka yang baik.
- **UU 27/2022 (PDP)** dalam desain aplikasi: kumpulkan **seperlunya** (minimisasi), ada **dasar pemrosesan** (mis. persetujuan atau kewajiban hukum), lindungi data pribadi **spesifik** (kesehatan, biometrik, keuangan pribadi, data anak), dan **anonimisasi/agregasi** sebelum publikasi. Ini sejalan dengan kewajiban **kerahasiaan data individu responden** dalam kegiatan statistik.
- Aplikasi pengumpulan data lapangan BPS memakai pola **CAPI** (wawancara dengan perangkat) / **CAWI** (isian mandiri lewat web): perlu **validasi isian di perangkat**, **mode luring + sinkronisasi**, dan enkripsi data di perangkat.

## Jebakan soal yang sering muncul
- Kebutuhan berubah-ubah → **Agile**; kebutuhan belum jelas → **Prototyping**; risiko tinggi → **Spiral**; kebutuhan stabil → **Waterfall**.
- **Daily Scrum ≠ Retrospective**: retrospektif membahas *cara kerja tim*, review membahas *produk*.
- **UAT dilakukan pengguna**, bukan programmer. **Regression test** setelah perubahan kode.
- **401** = belum login/terautentikasi; **403** = sudah login tetapi tidak berhak.
- **WHERE** sebelum agregasi, **HAVING** sesudahnya. 2NF = ketergantungan **parsial**; 3NF = **transitif**.
- Password = **hash + salt** (bcrypt/Argon2), bukan enkripsi. SQL injection → **parameterized query**.
- **PNG** untuk transparansi; **GIF** maks. 256 warna; **CMYK** untuk cetak; **vektor** untuk logo.
- Ukuran berkas pakai **÷ 8** (bit → byte). Codec ≠ container (MP4 adalah *container*).
- Pemeliharaan **adaptif** = menyesuaikan lingkungan; **perfektif** = menambah/meningkatkan fitur.
