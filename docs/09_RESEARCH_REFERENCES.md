# 09 — Referensi Riset dan Sumber Resmi

Dokumen ini mencatat standar, kerangka kerja, dan sumber belajar yang menjadi rujukan
desain platform dan mitigasi challenge. Seluruh lab dapat diselesaikan tanpa internet;
tautan di bawah adalah bacaan pengayaan.

## Standar dan kerangka kerja

1. **OWASP Top 10** — risiko aplikasi web utama (A01 Broken Access Control untuk IDOR
   dan path traversal, A03 Injection untuk SQLi/SSTI/XSS, A10 SSRF). https://owasp.org/www-project-top-ten/
2. **OWASP Application Security Verification Standard (ASVS)** dan **OWASP Cheat Sheet
   Series** — validasi input, autentikasi, manajemen sesi, kriptografi.
3. **CWE Top 25 (MITRE)** — CWE-22 Path Traversal, CWE-79 XSS, CWE-89 SQLi, CWE-94 Code
   Injection/SSTI, CWE-119/CWE-787 Buffer Overflow, CWE-134 Format String, CWE-918 SSRF,
   CWE-798 Hard-coded Credentials, CWE-326/327 Kriptografi Lemah. https://cwe.mitre.org/top25/
4. **NIST SP 800-61 Rev. 2** — Incident Handling Guide (persiapan, deteksi & analisis,
   containment/eradication/recovery, lesson learned). https://csrc.nist.gov/pubs/sp/800/61/r2/final
5. **NIST SP 800-63B** — panduan autentikasi & manajemen kredensial.
6. **MITRE ATT&CK** — taktik/teknik (credential dumping, scheduled task/cron, PowerShell,
   exfiltration over DNS). https://attack.mitre.org/
7. **CIS Benchmarks** — baseline hardening OS/layanan. https://www.cisecurity.org/cis-benchmarks
8. **Microsoft Security Baselines** dan **Active Directory Security Best Practices** —
   baseline Windows/AD, akun layanan, ACL. https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory

## Sumber belajar dan tools

9. **PortSwigger Web Security Academy** — SQLi, XSS, SSTI, LFI, SSRF, JWT. https://portswigger.net/web-security
10. **Payloads All The Things** — referensi pola payload. https://github.com/swisskyrepo/PayloadsAllTheThings
11. **GTFOBins** — Unix binaries untuk privilege escalation. https://gtfobins.github.io/
12. **CryptoHack** — latihan kriptografi (Vigenère, XOR, RSA, AES-CBC). https://cryptohack.org/
13. **CyberChef** — pengolahan data/encoding/decoding. https://gchq.github.io/CyberChef/
14. **Wireshark User's Guide** — analisis PCAP dan DNS. https://www.wireshark.org/docs/
15. **picoCTF** — latihan CTF ramah pemula. https://picoctf.org/

## Dasar teknis per kelas kerentanan

| Topik | Prinsip yang dilatih di lab |
| --- | --- |
| IDOR/BOLA | Otorisasi harus memeriksa kepemilikan objek per-request di server, bukan hanya autentikasi sesi |
| SQL injection | Prepared statement/parameter binding; enkripsi bukan pengganti query terparameter |
| SSTI | Jangan merender template dari input pengguna; sandbox/allowlist bila benar-benar perlu |
| Path traversal/LFI | Normalisasi path + allowlist direktori, tidak mengandalkan validasi string di klien |
| Stored XSS | Output encoding sesuai konteks, Content-Security-Policy, cookie `HttpOnly`/`SameSite` |
| JWT | Secret acak panjang & dikelola rahasia, rotasi, verifikasi algoritma & klaim |
| SSRF | Allowlist tujuan, blokir metadata/internal range, resolusi DNS aman |
| Known-plaintext XOR/Vigenère | Panjang kunci tidak menyelamatkan cipher yang dapat diprediksi; gunakan cipher modern terautentikasi |
| RSA textbook | Padding OAEP dan modulus memadai; `e=3` tanpa padding rentan cube-root |
| AES-CBC bit-flipping | Integritas butuh AEAD (GCM) atau MAC; CBC tanpa MAC dapat dimanipulasi |
| Disk/PNG/ZIP carving | Mengenali signature (ZIP `PK\x03\x04`, IEND PNG) dan analisis trailing data |
| DNS exfiltration | Deteksi label/subdomain tidak wajar, volume query, decode base32 |
| Log timeline | Korelasi waktu, IP, user agent, endpoint; hindari noise |
| PowerShell encoded | Decode base64 + UTF-16LE; event 4688 dan command line |
| Stack BOF | Batas input, stack canary, NX, ASLR, compiler hardening |
| Format string | Jangan pernah memakai input pengguna sebagai format string; argumen system V ABI |
| Binary/bytecode RE | Analisis statis (`objdump`, `strings`, `dis`, `marshal`) sebelum eksekusi |
| Phishing inert | Analisis statis tanpa eksekusi; IOC domain, URL, obfuscation |
| Shell history IR | Korelasi auth.log dan history akun layanan untuk staging data |
| Password cracking | Hash kuat + salt, password panjang/acak, pantau kebocoran; wordlist efisien untuk training |
| Unquoted service path | Kutip path layanan Windows, batasi izin direktori |
| Sudo pager/cron writable | Prinsip least privilege, `secure_path`, `NOPASSWD` diminimalkan, izin file cron |

## Catatan orisinalitas

Seluruh skenario, data sintetis, brief, hint, walkthrough, debrief, kode layanan, dan
test di repo ini ditulis khusus untuk `BELAJAR_MEMASAK_LKS_CYBER`. Referensi eksternal
tidak disalin; nama teknik dan standar disebut untuk atribusi konsep.
