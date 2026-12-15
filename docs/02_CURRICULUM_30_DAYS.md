# 02 — Kurikulum 30 Hari

Satu hari = satu challenge inti. Estimasi waktu tiap challenge diambil dari
`estimated_minutes` pada manifest (25–60 menit fokus lab); sesi belajar total 1–3 jam
sudah termasuk membaca brief, eksperimen, refleksi, dan pengayaan opsional.

## Struktur sesi harian (60–180 menit)

| Segmen | Durasi | Aktivitas |
| --- | --- | --- |
| 1. Brief & ruang lingkup | 5–10 menit | Baca cerita, objektif, kriteria sukses, dan `safe_scope`; nyalakan timer |
| 2. Pemanasan & catatan hipotesis | 10–15 menit | Tulis dugaan di tab Catatan; siapkan tool (CLI, browser, Python) |
| 3. Pengerjaan lab | 25–60 menit | Start lab via UI, analisis artefak/target, buka hint hanya jika perlu |
| 4. Submit flag | 5–10 menit | Kirim flag; perbaiki pendekatan jika salah |
| 5. Debrief, refleksi, mitigasi | 10–20 menit | Baca debrief, tulis jawaban refleksi, tandai perlu diulang bila ragu |
| 6. Pengayaan opsional | 15–60 menit | Resource eksternal, variasi serangan, atau VM guide untuk Boot2Root |

## Minggu 1 — Fondasi hardening dan web dasar (Hari 1–7)

| Hari | Challenge | Waktu | Fokus |
| --- | --- | --- | --- |
| 01 | Audit SSH & Sudo Server Absensi (`01-linux-ssh-sudo-audit`) | ±30 mnt | Mencocokkan konfigurasi SSH, sudoers, izin file dengan baseline; menggabungkan fragmen kontrol non-compliant |
| 02 | Triase SUID, Capability, dan Izin File (`02-linux-suid-triage`) | ±30 mnt | Menilai temuan eskalasi dari inventaris host sintetis |
| 03 | Baseline Layanan & Registry Windows (`03-windows-service-baseline`) | ±30 mnt | Audit export layanan, registry, akun, firewall |
| 04 | Postur Active Directory: ACL & Akun Layanan (`04-ad-acl-posture`) | ±40 mnt | Menemukan salah konfigurasi AD berisiko tinggi dari export JSON/teks |
| 05 | IDOR Portal Tiket Magang (`05-web-idor-invoice`) | ±30 mnt | Otorisasi objek pada API REST dan cookie sesi |
| 06 | SQL Injection pada Login Internal (`06-web-sqli-login`) | ±30 mnt | Manipulasi query login lewat input form/JSON |
| 07 | SSTI Preview Invoice (`07-web-ssti-preview`) | ±40 mnt | Render template pengguna tanpa sandbox |

## Minggu 2 — Web lanjutan dan kriptografi dasar (Hari 8–14)

| Hari | Challenge | Waktu | Fokus |
| --- | --- | --- | --- |
| 08 | Path Traversal Gateway Dokumen (`08-web-lfi-gateway`) | ±25 mnt | Keluar dari direktori dokumen publik |
| 09 | Stored XSS Buku Tamu & Admin Bot (`09-web-xss-guestbook`) | ±45 mnt | Payload tersimpan, listener HTTP lokal, bot admin |
| 10 | JWT HS256 dengan Secret Lemah (`10-web-jwt-weak-secret`) | ±40 mnt | Offline HMAC cracking + token forgery |
| 11 | Vigenère dengan Crib Header (`11-crypto-vigenere-crib`) | ±30 mnt | Known-plaintext pada cipher klasik |
| 12 | XOR Berulang dengan Prefix Diketahui (`12-crypto-xor-repeating`) | ±30 mnt | Pemulihan kunci XOR dari prefix |
| 13 | RSA Textbook dengan Eksponen Rendah (`13-crypto-rsa-low-exponent`) | ±40 mnt | Integer cube root tanpa padding |
| 14 | AES-CBC Bit-Flipping Token Sesi (`14-crypto-aes-cbc-bitflip`) | ±50 mnt | Integritas ciphertext dan modifikasi IV |

## Minggu 3 — Kriptografi lanjutan dan digital forensics (Hari 15–21)

| Hari | Challenge | Waktu | Fokus |
| --- | --- | --- | --- |
| 15 | Carving Arsip dari Citra Disk (`15-forensics-disk-carving`) | ±30 mnt | Signature file dan ekstraksi ZIP |
| 16 | DNS Exfiltration pada Capture PCAP (`16-forensics-pcap-dns-exfil`) | ±40 mnt | Rekonstruksi query DNS bertahap + base32 |
| 17 | Timeline Log Web & Webshell (`17-forensics-web-log-timeline`) | ±30 mnt | Memisahkan noise log, menemukan IP penyerang |
| 18 | Artefak Windows: PowerShell Terenkode (`18-forensics-windows-artifacts`) | ±35 mnt | Event 4688 + dekode `-Enc` (UTF-16LE/base64) |
| 19 | Stack Buffer Overflow Klasik (`19-binary-stack-bof`) | ±60 mnt | Analisis binary, offset stack, lompat ke `win` |
| 20 | Format String: Membaca Memori Proses (`20-binary-format-string`) | ±50 mnt | `printf(input)` dan argumen ke-7 |
| 21 | Reverse Engineering Pemeriksa Lisensi (`21-re-license-binary`) | ±40 mnt | Binary ter-strip dengan tabel XOR |

## Minggu 4 — Reverse engineering, defensive, dan misc (Hari 22–28)

| Hari | Challenge | Waktu | Fokus |
| --- | --- | --- | --- |
| 22 | Reverse Engineering Bytecode Python (`22-re-python-bytecode`) | ±35 mnt | `marshal`, `dis`, konstanta XOR 42 |
| 23 | Analisis Skrip Phishing Inert (`23-defensive-phishing-script`) | ±25 mnt | Analisis statis JavaScript tanpa eksekusi |
| 24 | Incident Response: Staging Data via Shell History (`24-defensive-webshell-ir`) | ±30 mnt | Korelasi auth.log dan bash history akun layanan |
| 25 | Steganografi PNG: Arsip setelah IEND (`25-misc-stego-png-zip`) | ±25 mnt | Trailing data setelah chunk IEND |
| 26 | SSRF URL Preview ke Metadata Internal (`26-web-ssrf-preview`) | ±35 mnt | Fetcher loopback dan header internal |
| 27 | Boot2Root Linux 1: Cron Script Writable (`27-boot2root-linux-cron`) | ±45 mnt | Simulator offline eskalasi cron |
| 28 | Boot2Root Linux 2: Sudo Pager (`28-boot2root-linux-sudo`) | ±30 mnt | Simulator offline sudo NOPASSWD pager |

## Minggu 5 — Boot2Root Windows, misc, dan penutup (Hari 29–30)

| Hari | Challenge | Waktu | Fokus |
| --- | --- | --- | --- |
| 29 | Boot2Root Windows: Unquoted Service Path (`29-boot2root-windows-unquoted`) | ±40 mnt | Simulator offline path layanan tanpa kutip |
| 30 | Password Cracking dengan Wordlist (`30-misc-password-cracking`) | ±25 mnt | SHA-256 dan wordlist attack |

> Catatan: pembagian minggu mengikuti `ceil(hari / 7)` pada Rencana 30 Hari di UI,
> sehingga Minggu 4 berisi Hari 22–28 dan Minggu 5 berisi Hari 29–30.

## Pengayaan opsional

- Challenge Boot2Root (27–29) menyertakan `VM_GUIDE.md` untuk peserta yang ingin
  mengulang skenario di VM lokal terisolasi milik sendiri. Panduan ini opsional dan
  bukan bagian yang diverifikasi otomatis oleh platform.
- Resource eksternal (OWASP, PortSwigger Academy, CIS Benchmarks, MITRE ATT&CK, NIST
  SP 800-61, CryptoHack, CyberChef, Wireshark, picoCTF, CWE Top 25, GTFOBins) tersedia
  di halaman **Referensi** dan `docs/06_RESOURCE_LIBRARY.md`.

## Ritme belajar yang disarankan

1. Kerjakan satu challenge per hari; hindari membuka hint sebelum menulis hipotesis.
2. Jika selesai dengan hint/walkthrough, tandai refleksi agar masuk antrean review dan
   ulangi challenge tersebut beberapa hari kemudian tanpa hint.
3. Isi refleksi dengan kata-kata sendiri: akar penyebab, bukti, dan mitigasi.
4. Gunakan timer sebagai kesadaran waktu, bukan tekanan; timer tidak memengaruhi skor.
