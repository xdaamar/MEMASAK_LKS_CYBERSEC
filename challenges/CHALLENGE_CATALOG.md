# Katalog 30 Challenge — Dapur LKS

Katalog ini adalah sumber ringkas untuk 30 challenge harian `BELAJAR_MEMASAK_LKS_CYBER`.
Setiap ID di bawah merujuk folder `challenges/<id>/` yang berisi `manifest.yaml`,
`PUBLIC_BRIEF.md`, `HINTS.yaml`, `WALKTHROUGH.md`, dan `DEBRIEF.md`. Kontrak metadata
divalidasi terhadap `schemas/challenge_manifest.schema.json`.

| Hari | ID | Judul | Domain | Tingkat | Runtime | Poin | Biaya hint |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | `01-linux-ssh-sudo-audit` | Audit SSH & Sudo Server Absensi | Hardening Linux & Windows | easy | artifact | 100 | 10/15/20 |
| 02 | `02-linux-suid-triage` | Triase SUID, Capability, dan Izin File | Hardening Linux & Windows | easy | artifact | 100 | 10/15/20 |
| 03 | `03-windows-service-baseline` | Baseline Layanan & Registry Windows | Hardening Linux & Windows | easy | artifact | 100 | 10/15/20 |
| 04 | `04-ad-acl-posture` | Postur Active Directory: ACL & Akun Layanan | Active Directory | medium | artifact | 200 | 20/30/40 |
| 05 | `05-web-idor-invoice` | IDOR Portal Tiket Magang | Offensive Web | easy | service | 100 | 10/15/20 |
| 06 | `06-web-sqli-login` | SQL Injection pada Login Internal | Offensive Web | easy | service | 100 | 10/15/20 |
| 07 | `07-web-ssti-preview` | SSTI Preview Invoice | Offensive Web | medium | service | 200 | 20/30/40 |
| 08 | `08-web-lfi-gateway` | Path Traversal Gateway Dokumen | Offensive Web | easy | service | 100 | 10/15/20 |
| 09 | `09-web-xss-guestbook` | Stored XSS Buku Tamu & Admin Bot | Offensive Web | medium | service | 200 | 20/30/40 |
| 10 | `10-web-jwt-weak-secret` | JWT HS256 dengan Secret Lemah | Offensive Web | medium | service | 200 | 20/30/40 |
| 11 | `11-crypto-vigenere-crib` | Vigenère dengan Crib Header | Kriptografi | easy | artifact | 100 | 10/15/20 |
| 12 | `12-crypto-xor-repeating` | XOR Berulang dengan Prefix Diketahui | Kriptografi | easy | artifact | 100 | 10/15/20 |
| 13 | `13-crypto-rsa-low-exponent` | RSA Textbook dengan Eksponen Rendah | Kriptografi | medium | artifact | 200 | 20/30/40 |
| 14 | `14-crypto-aes-cbc-bitflip` | AES-CBC Bit-Flipping Token Sesi | Kriptografi | hard | service | 300 | 30/45/60 |
| 15 | `15-forensics-disk-carving` | Carving Arsip dari Citra Disk | Digital Forensics | easy | artifact | 100 | 10/15/20 |
| 16 | `16-forensics-pcap-dns-exfil` | DNS Exfiltration pada Capture PCAP | Digital Forensics | medium | artifact | 200 | 20/30/40 |
| 17 | `17-forensics-web-log-timeline` | Timeline Log Web & Webshell | Digital Forensics | easy | artifact | 100 | 10/15/20 |
| 18 | `18-forensics-windows-artifacts` | Artefak Windows: PowerShell Terenkode | Digital Forensics | medium | artifact | 200 | 20/30/40 |
| 19 | `19-binary-stack-bof` | Stack Buffer Overflow Klasik | Binary Exploitation | hard | binary | 300 | 30/45/60 |
| 20 | `20-binary-format-string` | Format String: Membaca Memori Proses | Binary Exploitation | hard | binary | 300 | 30/45/60 |
| 21 | `21-re-license-binary` | Reverse Engineering Pemeriksa Lisensi | Reverse Engineering | medium | artifact | 200 | 20/30/40 |
| 22 | `22-re-python-bytecode` | Reverse Engineering Bytecode Python | Reverse Engineering | medium | artifact | 200 | 20/30/40 |
| 23 | `23-defensive-phishing-script` | Analisis Skrip Phishing Inert | Defensive Operations | easy | artifact | 100 | 10/15/20 |
| 24 | `24-defensive-webshell-ir` | Incident Response: Staging Data via Shell History | Defensive Operations | easy | artifact | 100 | 10/15/20 |
| 25 | `25-misc-stego-png-zip` | Steganografi PNG: Arsip setelah IEND | Misc & Steganography | easy | artifact | 100 | 10/15/20 |
| 26 | `26-web-ssrf-preview` | SSRF URL Preview ke Metadata Internal | Offensive Web | medium | service | 200 | 20/30/40 |
| 27 | `27-boot2root-linux-cron` | Boot2Root Linux 1: Cron Script Writable | Boot2Root | medium | guided | 200 | 20/30/40 |
| 28 | `28-boot2root-linux-sudo` | Boot2Root Linux 2: Sudo Pager | Boot2Root | easy | guided | 100 | 10/15/20 |
| 29 | `29-boot2root-windows-unquoted` | Boot2Root Windows: Unquoted Service Path | Boot2Root | medium | guided | 200 | 20/30/40 |
| 30 | `30-misc-password-cracking` | Password Cracking dengan Wordlist | Misc & Steganography | easy | artifact | 100 | 10/15/20 |

Total poin dasar: **4.800**. Total challenge: **30** (artifact 17, service 8, binary 2,
guided 3). Semua flag diverifikasi server-side; flag tidak pernah ada di katalog, brief,
hint, maupun frontend sebelum syarat unlock terpenuhi.

## Ringkasan per domain

| Domain | Hari | Fokus |
| --- | --- | --- |
| Hardening Linux & Windows | 01–03 | Audit SSH/sudoers, SUID/capability/izin file, baseline layanan & registry Windows dari export sintetis |
| Active Directory | 04 | ACL, akun layanan, GPO, dan postur keamanan AD dari export JSON/teks |
| Offensive Web | 05–10, 26 | IDOR, SQLi, SSTI, LFI/path traversal, stored XSS + admin bot, JWT secret lemah, SSRF |
| Kriptografi | 11–14 | Vigenère known-plaintext, XOR berulang, RSA low-exponent, AES-CBC bit-flipping |
| Digital Forensics | 15–18 | Carving ZIP dari disk image, DNS exfil di PCAP, timeline log web, artefak Windows |
| Binary Exploitation | 19–20 | Stack buffer overflow x86_64, format string read primitive |
| Reverse Engineering | 21–22 | Binary lisensi ter-strip (XOR 0x5A), bytecode Python (marshal + XOR 42) |
| Defensive Operations | 23–24 | Analisis statis skrip phishing inert, IR staging data lewat shell history |
| Boot2Root | 27–29 | Simulator offline cron writable, sudo pager, Windows unquoted service path + panduan VM opsional |
| Misc & Steganography | 25, 30 | PNG trailing ZIP, password cracking SHA-256 dengan wordlist |

## Rincian runtime dan berkas lab

| ID | Jenis | Berkas publik yang disiapkan |
| --- | --- | --- |
| `01-linux-ssh-sudo-audit` | artifact | `baseline.md`, `sshd_config`, `sudoers`, `permissions.txt`, 8 token kontrol |
| `02-linux-suid-triage` | artifact | `baseline.md`, `inventory.csv`, 8 token kontrol |
| `03-windows-service-baseline` | artifact | `baseline.md`, `services_export.json`, `registry_export.reg`, `accounts_export.txt`, `firewall_export.json`, 8 token kontrol |
| `04-ad-acl-posture` | artifact | `baseline.md`, `users_export.json`, `groups_export.json`, `acls_export.json`, `gpo_export.txt`, 8 token kontrol |
| `05-web-idor-invoice` | service | Layanan Flask loopback + `README.txt` |
| `06-web-sqli-login` | service | Layanan Flask loopback + `README.txt` |
| `07-web-ssti-preview` | service | Layanan Flask loopback + `README.txt` |
| `08-web-lfi-gateway` | service | Layanan Flask loopback + `README.txt`, `welcome.txt`, `panduan.txt` |
| `09-web-xss-guestbook` | service | Layanan Flask loopback + admin bot Chromium + `README.txt` |
| `10-web-jwt-weak-secret` | service | Layanan Flask loopback + `README.txt`, `wordlist.txt` |
| `11-crypto-vigenere-crib` | artifact | `ciphertext.txt`, `sample_header.txt` |
| `12-crypto-xor-repeating` | artifact | `ciphertext.bin`, `known_prefix.txt` |
| `13-crypto-rsa-low-exponent` | artifact | `public_key.json`, `ciphertext.txt` |
| `14-crypto-aes-cbc-bitflip` | service | Layanan Flask loopback + `README.txt` |
| `15-forensics-disk-carving` | artifact | `disk.img` |
| `16-forensics-pcap-dns-exfil` | artifact | `capture.pcap` |
| `17-forensics-web-log-timeline` | artifact | `access.log`, `README_IR.txt` |
| `18-forensics-windows-artifacts` | artifact | `security_events.json`, `powershell_history.txt` |
| `19-binary-stack-bof` | binary | `vuln`, `README.txt` + target TCP loopback |
| `20-binary-format-string` | binary | `fmt`, `README.txt` + target TCP loopback |
| `21-re-license-binary` | artifact | `license_check`, `README.txt` |
| `22-re-python-bytecode` | artifact | `verifier.pyc`, `README.txt` |
| `23-defensive-phishing-script` | artifact | `invoice_update.js`, `email.eml` |
| `24-defensive-webshell-ir` | artifact | `auth.log`, `bash_history_svc_backup.txt`, `incident_ticket.md` |
| `25-misc-stego-png-zip` | artifact | `poster.png` |
| `26-web-ssrf-preview` | service | Layanan Flask loopback + `README.txt` |
| `27-boot2root-linux-cron` | guided | `boot2root_sim.py`, `README_GUIDED.md`, `VM_GUIDE.md` |
| `28-boot2root-linux-sudo` | guided | `boot2root_sim.py`, `README_GUIDED.md`, `VM_GUIDE.md` |
| `29-boot2root-windows-unquoted` | guided | `boot2root_sim.py`, `README_GUIDED.md`, `VM_GUIDE.md` |
| `30-misc-password-cracking` | artifact | `hashes.txt`, `wordlist.txt`, `README.txt` |

## Catatan transparansi runtime

- **artifact**: tidak ada daemon; `Start lab` menyalin artefak deterministik ke workspace
  publik challenge dan peserta mengunduhnya lewat UI/API.
- **service**: layanan Flask sintetis berjalan sebagai child process terkelola di
  `127.0.0.1` dengan port dinamis; tidak ada egress internet yang dibutuhkan.
- **binary**: binary ELF x86_64 dibangun dari sumber di `labs/binaries/` dan dijalankan
  di balik wrapper TCP loopback.
- **guided**: tiga challenge Boot2Root memakai simulator offline deterministik
  (`boot2root_sim.py`) dan panduan VM opsional (`VM_GUIDE.md`). Ini **bukan** VM nyata
  yang dijalankan otomatis; banner UI menyatakannya secara eksplisit. Lihat
  `docs/07_OPERATIONS_AND_SAFETY.md` untuk batasan platform.
