# 01 — Matriks Skill LKS 2026

Dokumen ini memetakan 30 challenge ke kelompok kompetensi kisi-kisi LKS Cyber Security
SMK yang dirujuk handoff: hardening Linux/Windows, Active Directory, offensive web CTF,
kriptografi, digital forensics, binary exploitation, reverse engineering, defensive CTF,
Boot2Root, dan misc/steganography. Karena dokumen kisi-kisi resmi tidak disertakan dalam
paket awal, pemetaan ini adalah rekonstruksi setia dari kategori eksplisit di
`OPEN_CODE_EXECUTION_BRIEF.md` dan tetap menjadi kontrak registry (`manifest.yaml`).

## Matriks 30 hari

| Hari | ID | Domain | Kategori | Skill utama | Prasyarat | Runtime | Tingkat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | `01-linux-ssh-sudo-audit` | Hardening Linux & Windows | hardening | Audit konfigurasi SSH; review kebijakan sudo; hardening izin file | Dasar perintah Linux; membaca konfigurasi layanan | artifact | easy |
| 02 | `02-linux-suid-triage` | Hardening Linux & Windows | hardening | Triase SUID; analisis Linux capability; audit izin file | Izin file Linux; konsep SUID/capability | artifact | easy |
| 03 | `03-windows-service-baseline` | Hardening Linux & Windows | hardening | Audit layanan Windows; analisis registry; hardening akun & firewall | Dasar Windows; membaca JSON/REG | artifact | easy |
| 04 | `04-ad-acl-posture` | Active Directory | hardening | Audit Active Directory; analisis ACL/DCSync; hardening akun layanan | Konsep AD, user/group, ACL | artifact | medium |
| 05 | `05-web-idor-invoice` | Offensive Web | web | Eksplorasi API REST; IDOR/BOLA; analisis sesi cookie | HTTP, REST, cookie/session | service | easy |
| 06 | `06-web-sqli-login` | Offensive Web | web | SQL injection; manipulasi query login; pengujian API | SQL dasar; HTTP request | service | easy |
| 07 | `07-web-ssti-preview` | Offensive Web | web | SSTI; Jinja2 exploitation; eksplorasi API | Template engine; Python/Jinja2 | service | medium |
| 08 | `08-web-lfi-gateway` | Offensive Web | web | Path traversal/LFI; analisis filesystem layout; HTTP testing | Path file; HTTP parameter | service | easy |
| 09 | `09-web-xss-guestbook` | Offensive Web | web | Stored XSS; cookie theft; listener HTTP lokal; pengujian admin bot | JavaScript; HTTP; cookie | service | medium |
| 10 | `10-web-jwt-weak-secret` | Offensive Web | web | Analisis JWT; offline HMAC cracking; token forgery | Base64url; HMAC-SHA256 | service | medium |
| 11 | `11-crypto-vigenere-crib` | Kriptografi | crypto | Kriptografi klasik; known-plaintext attack; Vigenère | Operasi modulo alfabet | artifact | easy |
| 12 | `12-crypto-xor-repeating` | Kriptografi | crypto | XOR cipher; known-plaintext attack; manipulasi byte Python | XOR; operasi byte | artifact | easy |
| 13 | `13-crypto-rsa-low-exponent` | Kriptografi | crypto | RSA; low-exponent attack; integer nth root | RSA dasar; akar pangkat tiga | artifact | medium |
| 14 | `14-crypto-aes-cbc-bitflip` | Kriptografi | crypto | Mode AES-CBC; bit-flipping attack; integritas data | Hubungan XOR, CBC, IV | service | hard |
| 15 | `15-forensics-disk-carving` | Digital Forensics | forensics | File carving; analisis signature; ekstraksi ZIP | Struktur file biner; hex editor | artifact | easy |
| 16 | `16-forensics-pcap-dns-exfil` | Digital Forensics | forensics | Analisis PCAP; DNS exfiltration; decode base32 | DNS; Wireshark/Scapy; base32 | artifact | medium |
| 17 | `17-forensics-web-log-timeline` | Digital Forensics | forensics | Analisis access log; rekonstruksi timeline; decode base64 | Format access log web | artifact | easy |
| 18 | `18-forensics-windows-artifacts` | Digital Forensics | forensics | Analisis event Windows; dekode PowerShell `-Enc`; DFIR timeline | Event log Windows; base64/UTF-16LE | artifact | medium |
| 19 | `19-binary-stack-bof` | Binary Exploitation | binary_exploitation | Analisis binary; stack buffer overflow; overwrite return address; Python socket | x86_64 calling convention; stack frame | binary | hard |
| 20 | `20-binary-format-string` | Binary Exploitation | binary_exploitation | Format string vulnerability; analisis ELF; x86_64 calling convention | `printf` format specifier; register arg | binary | hard |
| 21 | `21-re-license-binary` | Reverse Engineering | reverse_engineering | Reverse engineering binary; analisis XOR; `objdump`/`strings` | ELF dasar; XOR | artifact | medium |
| 22 | `22-re-python-bytecode` | Reverse Engineering | reverse_engineering | Reverse engineering Python bytecode; marshal/`dis`; analisis XOR | Anatomi `.pyc`; Python `marshal` | artifact | medium |
| 23 | `23-defensive-phishing-script` | Defensive Operations | defensive | Analisis phishing; analisis statis JavaScript; hex decoding | Dasar JavaScript; IOC | artifact | easy |
| 24 | `24-defensive-webshell-ir` | Defensive Operations | defensive | Incident response; analisis auth.log; rekonstruksi bukti | Log Linux; dasar IR | artifact | easy |
| 25 | `25-misc-stego-png-zip` | Misc & Steganography | misc | Steganografi dasar; analisis file biner; carving ZIP | Struktur PNG/ZIP; hex | artifact | easy |
| 26 | `26-web-ssrf-preview` | Offensive Web | web | SSRF; analisis alur request server; eksplorasi API | HTTP request; header internal | service | medium |
| 27 | `27-boot2root-linux-cron` | Boot2Root | boot2root | Audit Linux lokal; eksploitasi cron writable; privilege escalation | Izin file; cron | guided | medium |
| 28 | `28-boot2root-linux-sudo` | Boot2Root | boot2root | Enumerasi sudo; privilege escalation Linux; sudoers misconfiguration | sudo; GTFOBins | guided | easy |
| 29 | `29-boot2root-windows-unquoted` | Boot2Root | boot2root | Privilege escalation Windows; unquoted service path; audit izin direktori | Service Windows; path | guided | medium |
| 30 | `30-misc-password-cracking` | Misc & Steganography | misc | Password cracking; hashing SHA-256; analisis wordlist | Hash; wordlist attack | artifact | easy |

## Distribusi kompetensi

| Domain | Jumlah | Hari |
| --- | --- | --- |
| Hardening Linux & Windows | 3 | 01, 02, 03 |
| Active Directory | 1 | 04 |
| Offensive Web | 7 | 05, 06, 07, 08, 09, 10, 26 |
| Kriptografi | 4 | 11, 12, 13, 14 |
| Digital Forensics | 4 | 15, 16, 17, 18 |
| Binary Exploitation | 2 | 19, 20 |
| Reverse Engineering | 2 | 21, 22 |
| Defensive Operations | 2 | 23, 24 |
| Misc & Steganography | 2 | 25, 30 |
| Boot2Root | 3 | 27, 28, 29 |

Distribusi tingkat kesulitan: easy 16, medium 11, hard 3. Distribusi runtime:
artifact 17, service 8, binary 2, guided 3.

## Cakupan keterampilan yang tidak dijalankan sebagai VM/AD nyata

Challenge Windows/AD (03, 04, 29) dan eksploitasi layanan (05–10, 14, 26) tidak
menjalankan Windows Server, domain controller, atau layanan rentan di luar loopback.
Peserta melatih keterampilan analisis dan eksploitasi melalui:

- export/snapshot sintetis untuk hardening Windows/AD (03, 04);
- simulator offline deterministik untuk Boot2Root Windows/Linux (27–29), dengan panduan
  VM opsional sebagai pengayaan;
- layanan Flask sintetis loopback untuk web dan AES-CBC.

Matriks runtime lengkap dan batasannya ada di `docs/IMPLEMENTATION_STATUS.md`.
