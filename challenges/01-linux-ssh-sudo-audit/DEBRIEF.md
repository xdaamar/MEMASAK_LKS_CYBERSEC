# Debrief — Audit SSH & Sudo Server Absensi

## Kenapa ini penting

Kesalahan konfigurasi SSH dan sudo adalah pintu masuk paling umum pada server Linux.
`PermitRootLogin yes` dan `PasswordAuthentication yes` membuka brute-force langsung ke akun
root, sedangkan `NOPASSWD: ALL` membuat satu akun magang bocor berarti akses penuh.
Skrip backup yang world-writable memungkinkan siapa pun menyisipkan perintah yang kelak
dijalankan root (atau cron).

## Pola pikir auditor

Audit yang baik bekerja dari baseline yang eksplisit, memeriksa bukti satu per satu, dan
tidak berasumsi. Kontrol compliant tetap dicatat agar laporan tidak bias.

## Mitigasi lanjutan

- Gunakan manajemen konfigurasi (Ansible/Chef) dan uji kepatuhan otomatis (OpenSCAP).
- Terapkan prinsip least privilege pada sudoers dan audit berkala `sudo -l`.
- Monitor perubahan izin file pada direktori eksekusi (`auditd`, `inotifywait`).
