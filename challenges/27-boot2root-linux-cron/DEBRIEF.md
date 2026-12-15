# Debrief — Boot2Root Linux 1: Cron Script Writable

## Catatan kejujuran lab

Simulator ini meniru pemeriksaan izin POSIX dan eksekusi skrip cron oleh root secara
deterministik. Ia tidak menjalankan cron atau perubahan izin nyata. Tujuannya melatih pola
berpikir audit dan eskalasi tanpa memerlukan VM/Docker.

## Rantai eskalasi

1. Layanan cron root mengeksekusi `/opt/backup/run.sh` setiap menit.
2. Skrip world-writable (0777) → user biasa dapat mengganti isinya.
3. Perintah pengganti berjalan dengan hak root → data root dapat disalin ke lokasi terbaca.

## Mitigasi

- Semua skrip yang dieksekusi root harus dimiliki root, mode 0755, dan berada di direktori
  yang tidak dapat ditulis selain root.
- Audit cron/systemd timer secara berkala dan monitor integritas file.
- Prinsip least privilege: jalankan backup dengan user khusus tanpa hak baca seluruh `/root`.
