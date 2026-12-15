# 06 — Perpustakaan Resource

Resource eksternal bersifat **opsional** dan tidak dibutuhkan untuk menyelesaikan lab
(seluruh lab berjalan offline di loopback). Daftar ini dikembalikan oleh
`GET /api/resources` dan ditampilkan di halaman **Referensi** (`/referensi`).

| ID | Judul | Kategori | Hari terkait | URL |
| --- | --- | --- | --- | --- |
| `owasp-top10` | OWASP Top 10 | Web | 5–10, 26 | https://owasp.org/www-project-top-ten/ |
| `portswigger-academy` | PortSwigger Web Security Academy | Web | 5–10, 26 | https://portswigger.net/web-security |
| `payloads-all-the-things` | Payloads All The Things | Web | 6–10, 26 | https://github.com/swisskyrepo/PayloadsAllTheThings |
| `gtfobins` | GTFOBins | Boot2Root | 27, 28 | https://gtfobins.github.io/ |
| `cis-benchmarks` | CIS Benchmarks | Hardening | 1–4 | https://www.cisecurity.org/cis-benchmarks |
| `microsoft-security-baselines` | Microsoft Security Baselines | Hardening | 3, 29 | https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-baselines |
| `ad-security-best-practices` | Active Directory Security Best Practices | Hardening | 4 | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory |
| `mitre-attack` | MITRE ATT&CK | Defensive | 17, 18, 23, 24 | https://attack.mitre.org/ |
| `nist-incident-handling` | NIST SP 800-61 Incident Handling Guide | Defensive | 17, 23, 24 | https://csrc.nist.gov/pubs/sp/800/61/r2/final |
| `cryptohack` | CryptoHack | Cryptography | 11–14 | https://cryptohack.org/ |
| `cyberchef` | CyberChef | Forensics | 15–18, 22, 23, 25, 30 | https://gchq.github.io/CyberChef/ |
| `wireshark-docs` | Wireshark User's Guide | Forensics | 16, 24 | https://www.wireshark.org/docs/ |
| `picoctf` | picoCTF | Latihan | 11, 12, 15, 16, 21, 22, 25 | https://picoctf.org/ |
| `cwe-top25` | CWE Top 25 Most Dangerous Software Weaknesses | Web | 6, 7, 8, 19, 20 | https://cwe.mitre.org/top25/ |

## Cara memakai resource dengan sehat

1. Selesaikan dulu percobaan mandiri di lab lokal; gunakan resource saat menemui
   kebuntuan konseptual atau ingin memperdalam mitigasi.
2. Jangan menempelkan payload dari internet tanpa memahami mengapa ia bekerja; tulis
   hipotesis dan alasan di Catatan.
3. Tidak ada resource yang perlu diakses agar skor/flag bisa diperoleh — platform tidak
   melakukan pemeriksaan koneksi internet.
4. Untuk Boot2Root (27–29), `VM_GUIDE.md` di workspace challenge berisi panduan opsional
   membangun ulang skenario di VM lokal terisolasi milik sendiri; platform tidak
   menyediakan atau menjalankan VM tersebut.
