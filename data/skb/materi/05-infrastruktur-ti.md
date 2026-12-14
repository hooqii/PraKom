# Infrastruktur TI

Sumber: **suplemen, bukan dari folder SKB_Materi.** Disusun dari standar & rujukan umum (model OSI ISO/IEC 7498-1, RFC IETF, NIST SP 800-145 untuk cloud, Uptime Institute untuk tier data center, ISO/IEC 27001:2022) dan regulasi infrastruktur SPBE (Perpres 95/2018, PP 71/2019). Bidang ini adalah satu dari tiga uraian tugas Prakom di SSCASN 2026: *Tata Kelola & Tata Laksana TI, **Infrastruktur TI**, Sistem Informasi & Multimedia*. Soal pada bidang ini cenderung **kasus singkat + hitungan ringan** (subnet, availability, RAID, backup).

## 1. Model jaringan & protokol

| Lapisan OSI | TCP/IP | Fungsi kunci | Contoh protokol / perangkat |
|---|---|---|---|
| 7 Application | Application | layanan ke pengguna | HTTP/S, DNS, SMTP, FTP, SSH |
| 6 Presentation | Application | **format, enkripsi, kompresi** | TLS (secara konsep), JPEG, ASCII |
| 5 Session | Application | membuka/menutup sesi | RPC, NetBIOS |
| 4 Transport | Transport | **end-to-end, port, segmentasi** | TCP (andal), UDP (cepat) |
| 3 Network | Internet | **alamat logis (IP), routing** | IP, ICMP · **router**, switch L3 |
| 2 Data link | Network access | **frame, alamat MAC** | Ethernet, ARP, VLAN · **switch**, bridge |
| 1 Physical | Network access | bit, sinyal, media | kabel UTP/FO · hub, repeater |

- **TCP**: *connection-oriented*, *three-way handshake* **SYN → SYN-ACK → ACK**, ada retransmisi & urutan. **UDP**: *connectionless*, tanpa jaminan, latensi rendah (streaming, VoIP, DNS query).
- **Port standar yang wajib hafal:** 20/21 FTP · **22 SSH/SFTP** · 23 Telnet · **25 SMTP** · **53 DNS** · 67/68 DHCP · **80 HTTP** · 110 POP3 · 123 NTP · 143 IMAP · 161 SNMP · **443 HTTPS** · 3306 MySQL · 3389 RDP · 5432 PostgreSQL.
- **DNS record:** **A** (nama → IPv4), **AAAA** (nama → IPv6), **CNAME** (alias), **MX** (server surel), **PTR** (IP → nama, *reverse*), **TXT** (SPF/DKIM/verifikasi), **NS** (server otoritatif).
- **DHCP (DORA):** **Discover → Offer → Request → Acknowledge**.
- **ARP**: IP → MAC di jaringan lokal. **ICMP**: pesan kontrol/error (ping, traceroute).

## 2. Pengalamatan IPv4 & subnetting

- **Rumus:** jumlah host terpakai = **2^(32 − prefix) − 2** (dikurangi alamat *network* & *broadcast*). Jumlah subnet dari pemecahan = **2^(bit yang dipinjam)**.
- **Cara cepat (block size):** block = 256 − nilai oktet mask. Contoh /26 → mask 255.255.255.**192** → block **64** → subnet .0, .64, .128, .192.

| Prefix | Mask oktet akhir | Block | Host terpakai |
|---|---|---|---|
| /24 | 0 | 256 | 254 |
| /25 | 128 | 128 | 126 |
| /26 | 192 | 64 | 62 |
| /27 | 224 | 32 | 30 |
| /28 | 240 | 16 | 14 |
| /29 | 248 | 8 | 6 |
| /30 | 252 | 4 | 2 (link point-to-point) |

- Contoh: host **10.10.5.77/27** → block 32 → network **10.10.5.64**, host pertama .65, host terakhir **.94**, broadcast **.95**.
- **Pilih prefix dari kebutuhan host:** butuh 50 host → /26 (62); butuh 120 host → /25 (126). *Selalu pilih yang terkecil yang masih cukup.*
- **IP privat (RFC 1918):** 10.0.0.0/8 · **172.16.0.0/12 (172.16–172.31)** · 192.168.0.0/16. **169.254.x.x** = APIPA (DHCP gagal). **127.0.0.1** = loopback.
- **NAT/PAT**: banyak IP privat keluar memakai satu IP publik (PAT membedakan dengan nomor port).
- **IPv6**: **128 bit**, heksadesimal 8 blok; nol berurutan disingkat **`::` (hanya sekali)**; **tidak ada broadcast** (memakai multicast); link-local **fe80::/10**; loopback **::1**.

## 3. Switching, routing & jaringan kampus

- **VLAN** memisahkan *broadcast domain* secara logis di satu switch; antar-VLAN butuh **router / switch L3** (*inter-VLAN routing*). Port **trunk (802.1Q)** membawa banyak VLAN.
- **Routing statis** (manual, cocok jaringan kecil) vs **dinamis**: **RIP** (*distance vector*, metrik hop, maks. **15** hop), **OSPF** (*link state*, metrik *cost*, cepat konvergen, untuk internal), **BGP** (*path vector*, antar-AS/ISP).
- **Topologi:** star (paling umum; titik tunggal di switch pusat), bus, ring, **mesh** (redundansi tertinggi, biaya tinggi).
- **Media:** UTP Cat6 (≤ 100 m), **fiber optik** (jarak jauh, kebal interferensi elektromagnetik), nirkabel. **Wi-Fi 6 = 802.11ax**; enkripsi yang disarankan **WPA3** (WEP/WPA lama tidak aman).
- **QoS**: memprioritaskan trafik sensitif latensi (VoIP, video conference) di atas trafik massal (unduhan).
- **Bandwidth vs throughput**: bandwidth = kapasitas maksimum; throughput = laju aktual yang tercapai. **Latency** = waktu tunda; **jitter** = variasi latency (mengganggu VoIP).

## 4. Server, storage & data center

| RAID | Minimal disk | Toleransi | Kapasitas terpakai | Catatan |
|---|---|---|---|---|
| 0 | 2 | **tidak ada** | 100% | striping, tercepat |
| 1 | 2 | 1 disk | 50% | mirroring |
| 5 | 3 | **1 disk** | (n − 1)/n | striping + parity |
| 6 | 4 | **2 disk** | (n − 2)/n | double parity |
| 10 | 4 | 1 per pasangan mirror | 50% | mirror + stripe, performa & redundansi |

- Contoh: 6 disk × 4 TB RAID 5 → **20 TB**; RAID 6 → **16 TB**; RAID 10 → **12 TB**. **RAID bukan backup** (file terhapus/terenkripsi ransomware ikut tereplikasi).
- **DAS** (terpasang langsung) · **NAS** (berbagi berkas lewat jaringan, *file-level*: NFS/SMB) · **SAN** (jaringan khusus storage, *block-level*: iSCSI/Fibre Channel).
- **Tier data center (Uptime Institute):**

| Tier | Ketersediaan | Ciri |
|---|---|---|
| I | 99,671% | komponen dasar, tanpa redundansi |
| II | 99,741% | komponen redundan (N+1) |
| III | 99,982% | ***concurrently maintainable*** (pemeliharaan tanpa mematikan layanan) |
| IV | 99,995% | ***fault tolerant*** (tahan satu kegagalan apa pun) |

- **UPS** menjembatani listrik sampai **genset** menyala. **PUE** = total daya fasilitas ÷ daya perangkat TI (ideal mendekati **1,0**).

## 5. Virtualisasi & cloud

- **Hypervisor tipe 1** (*bare metal*: ESXi, Hyper-V, KVM) untuk server produksi; **tipe 2** (*hosted*: VirtualBox) di atas OS. **Container** (Docker) berbagi **kernel OS host**, sehingga lebih ringan daripada VM. Orkestrasi: Kubernetes.
- **NIST SP 800-145, 5 karakteristik cloud:** *on-demand self-service, broad network access, resource pooling, **rapid elasticity**, measured service*.
- **Model layanan & tanggung jawab:**

| Model | Penyedia mengelola | Pelanggan mengelola | Contoh |
|---|---|---|---|
| **IaaS** | fisik, jaringan, virtualisasi | **OS, middleware, aplikasi, data** | VM di cloud |
| **PaaS** | + OS & runtime | **aplikasi & data** | platform deploy aplikasi, DBaaS |
| **SaaS** | seluruh tumpukan | data & pengaturan pengguna | surel, office online |

- **Deployment:** public, private, **community**, **hybrid**. **Data pelanggan selalu menjadi tanggung jawab pelanggan** (*shared responsibility*).
- **Skalabilitas vertikal** (*scale up*: tambah CPU/RAM satu server) vs **horizontal** (*scale out*: tambah server di belakang **load balancer**). **Edge computing** memproses data dekat sumbernya untuk menekan latensi. **IaC** (Terraform, Ansible) mengelola infrastruktur lewat kode yang berversi.

## 6. Ketersediaan, backup & kontinuitas

| Availability | Downtime per tahun (≈) |
|---|---|
| 99% | 3,65 hari |
| 99,9% | 8,76 jam |
| 99,95% | 4,38 jam |
| 99,99% | 52,6 menit |
| 99,999% | 5,26 menit |

- **RPO** (*Recovery Point Objective*) = **batas data yang boleh hilang** (diukur ke belakang dari saat bencana) → menentukan **frekuensi backup/replikasi**. **RTO** (*Recovery Time Objective*) = **batas lama layanan boleh mati** → menentukan **jenis DR site & prosedur pemulihan**.
- **Backup:** **full** (semua) · **incremental** (berubah sejak backup *apa pun* terakhir: backup cepat, **restore lambat** karena butuh full + semua incremental) · **differential** (berubah sejak **full** terakhir: restore cukup full + differential terakhir).
- **Aturan 3-2-1:** **3** salinan data, **2** jenis media berbeda, **1** salinan di luar lokasi (*off-site*, idealnya *offline/immutable* agar tahan ransomware). **Uji restore secara berkala**; backup yang tidak pernah diuji belum terbukti bisa dipulihkan.
- **DR site:** **hot** (siap seketika, replikasi real time, paling mahal) · **warm** (perangkat siap, data perlu dimuat) · **cold** (hanya ruang & listrik, paling lama pulih).
- **High availability**: menghilangkan *single point of failure* (server cluster, link ganda, power ganda). **Load balancing** membagi beban; **clustering** aktif-aktif / aktif-pasif untuk *failover*.
- **Monitoring**: SNMP, *log* terpusat, **NTP** untuk menyamakan waktu (penting bagi korelasi log & forensik).

## 7. Keamanan infrastruktur

- **Atribut keamanan SPBE:** kerahasiaan, keutuhan, ketersediaan, **keaslian**, ***nonrepudiation*** (nirsangkal).
- **Firewall**: *packet filtering* (L3/L4) · *stateful inspection* · **NGFW / WAF** (L7; WAF khusus melindungi aplikasi web). **DMZ** = segmen untuk server publik, terpisah dari jaringan internal.
- **IDS** mendeteksi & memberi peringatan (pasif); **IPS** berada *in-line* & **memblokir** (aktif). **SIEM** = korelasi log dari banyak sumber; **SOC** = tim/fungsi pemantauan 24×7.
- **Kriptografi:**
  - **Simetris** (satu kunci; AES): cepat, untuk enkripsi data massal; masalahnya distribusi kunci.
  - **Asimetris** (pasangan kunci; RSA, ECC): **enkripsi** dengan kunci publik penerima; **tanda tangan digital** dibuat dengan **kunci privat pengirim** dan diverifikasi dengan **kunci publik pengirim** → keaslian, keutuhan, nirsangkal.
  - **Hash** (SHA-256): satu arah, untuk **integritas**; MD5/SHA-1 sudah tidak layak.
  - **PKI / CA** menerbitkan **sertifikat digital** yang mengikat kunci publik ke identitas. **TLS** (HTTPS) memakai asimetris untuk pertukaran kunci, lalu simetris untuk data.
- **Ancaman:** DDoS (ketersediaan) · **ransomware** (enkripsi data, minta tebusan) · phishing/rekayasa sosial · MITM · eksploitasi kerentanan yang belum di-*patch* (**zero-day** = belum ada patch).
- **Kontrol:** *defense in depth* (berlapis), **least privilege**, **MFA**, segmentasi jaringan, **patch management** (uji di staging → jadwalkan → terapkan → verifikasi), **hardening** (matikan layanan/port tak terpakai), **zero trust** (*never trust, always verify*; tidak ada kepercayaan otomatis berdasarkan lokasi jaringan), **VPN** untuk akses jarak jauh terenkripsi.
- **ISO/IEC 27001:2022** Annex A: **93 kontrol** dalam 4 tema (organisasi 37, manusia 8, fisik 14, teknologi 34).

## 8. Infrastruktur SPBE & regulasi terkait

- **Perpres 95/2018 (SPBE):** infrastruktur SPBE **nasional** terdiri atas **Pusat Data Nasional**, **Jaringan Intra Pemerintah**, dan **Sistem Penghubung Layanan Pemerintah (SPLP)**. Instansi menggunakan infrastruktur bersama ini dan **tidak membangun sendiri** yang sudah disediakan secara nasional, kecuali dengan pertimbangan sesuai ketentuan.
- **Audit TIK** dalam SPBE meliputi audit **infrastruktur**, **aplikasi**, dan **keamanan** SPBE.
- **PP 71/2019 (PSTE):** Penyelenggara Sistem Elektronik **lingkup publik** wajib mengelola, memproses, dan/atau menyimpan sistem & data elektroniknya **di wilayah Indonesia**, kecuali teknologi penyimpanannya tidak tersedia di dalam negeri.
- **BSSN** membina keamanan siber & persandian; insiden keamanan di instansi ditangani **tim tanggap insiden siber (CSIRT/TTIS)** instansi dan dikoordinasikan dengan BSSN. Kerangka nasionalnya **Perpres 47/2023** (Strategi Keamanan Siber Nasional & Manajemen Krisis Siber).
- Kaitan dengan modul: insiden & perubahan infrastruktur dikelola memakai proses **ITIL** (modul Manajemen Layanan TI), dan risikonya dinilai memakai **PermenPAN-RB 5/2020** (modul Manajemen Risiko TI, kategori *Infrastruktur* & *Keamanan*).

## Jebakan soal yang sering muncul
- **Switch = L2 (MAC)**, **router = L3 (IP)**. Enkripsi & kompresi = **Presentation**, bukan Transport.
- Host terpakai = 2ⁿ **− 2**; /30 hanya **2 host**. Broadcast = alamat **terakhir** di blok, bukan .255 (kecuali /24).
- 172.**32**.x.x **bukan** IP privat (rentangnya hanya 172.16–172.31).
- **RAID bukan backup.** RAID 5 tahan 1 disk, RAID 6 tahan 2 disk, RAID 0 tidak tahan sama sekali.
- **RPO → data (frekuensi backup)**, **RTO → waktu (kecepatan pulih)**.
- Restore tercepat: **differential** (full + 1 file); backup tercepat & terhemat ruang: **incremental**.
- Tanda tangan digital memakai **kunci privat pengirim**, enkripsi kerahasiaan memakai **kunci publik penerima**.
- IDS **mendeteksi**, IPS **mencegah/memblokir**. Tier III = *concurrently maintainable*, Tier IV = *fault tolerant*.
- Pada IaaS, **patch OS menjadi tanggung jawab pelanggan**; pada SaaS tidak.
