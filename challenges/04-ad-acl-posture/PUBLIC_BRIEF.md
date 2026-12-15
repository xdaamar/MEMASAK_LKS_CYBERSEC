# Cerita

Tim keamanan daerah meninjau postur Active Directory sebuah unit sekolah. Sebuah
domain controller dijadwalkan di-hardening sebelum ujian nasional berbasis komputer.
Kamu menerima export pengguna, grup, ACL, dan ringkasan GPO—semuanya sintetis.

# Misi

1. Pahami delapan kontrol di `baseline.md`.
2. Periksa `users_export.json`, `groups_export.json`, `acls_export.json`, dan `gpo_export.txt`.
3. Tandai kontrol yang **tidak sesuai baseline**.
4. Gabungkan fragmen `token_Cxx.txt` kontrol non-compliant sesuai urutan ID.
5. Bungkus menjadi `LKS{...}` dan submit.

# Berkas

- `baseline.md` — kontrol AD C01–C08
- `users_export.json` — atribut akun (SPN, panjang password, flag risiko)
- `groups_export.json` — keanggotaan grup
- `acls_export.json` — hak replikasi direktori
- `gpo_export.txt` — SMB signing, umur password krbtgt, LDAP signing
- `token_C01.txt` … `token_C08.txt` — fragmen per kontrol

# Ruang Lingkup Aman

Kerjakan sebagai analisis dokumen. Jangan memindai atau menyerang domain nyata.
