# Cerita

Sebuah tiket insiden (IR-2026-014) melaporkan login mencurigakan ke server backup. Kamu
menerima `auth.log`, riwayat shell akun layanan `svc_backup`, dan ringkasan tiket. Penyerang
diduga memindahkan data secara bertahap ke direktori sementara sebelum menghapus jejaknya.

# Misi

1. Baca `incident_ticket.md`, `auth.log`, dan `bash_history_svc_backup.txt`.
2. Tentukan akun yang terkompromi.
3. Rekonstruksi data yang distaging melalui perintah di riwayat shell.
4. Decode data tersebut untuk memperoleh `LKS{...}` dan submit.

# Berkas

- `auth.log` — log autentikasi sintetis
- `bash_history_svc_backup.txt` — riwayat perintah akun layanan
- `incident_ticket.md` — ringkasan tiket

# Ruang Lingkup Aman

Analisis teks offline. Jangan melakukan login atau koneksi ke alamat di log.
