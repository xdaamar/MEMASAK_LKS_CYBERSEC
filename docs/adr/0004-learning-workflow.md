# ADR-0004: Alur Belajar, Hint, Surrender, Walkthrough

- Status: Accepted
- Tanggal: 2026-12-15

## Keputusan

- **Hint berjenjang**: 3 hint per challenge di `HINTS.yaml` (level 1 observasi konsep,
  level 2 hipotesis/keluarga teknik atau tool, level 3 area pemeriksaan/relasi
  input-output). Hint dibuka satu per satu via
  `POST /api/challenges/{id}/hints/{level}/unlock`; server menolak level yang melompati
  prasyarat. Isi hint terkunci tidak pernah dikirim ke frontend.
- **Surrender eksplisit**: `POST /api/challenges/{id}/surrender` wajib body
  `{"confirm": true}` (dan UI memakai dialog konfirmasi terpisah). Server mencatat
  `surrendered_at` dan `walkthrough_unlocked_at`. Jika belum solve, status menjadi
  `walkthrough_open`; jika sudah solve, status tetap `solved` dan skor tidak berubah.
  Tidak ada auto-unlock berdasarkan jumlah gagal, shortcut keyboard, atau endpoint tanpa
  pengecekan status.
- **Walkthrough terkunci**: `GET /api/challenges/{id}/walkthrough` mengembalikan 403
  sampai surrender tercatat. Walkthrough dan debrief hanya dikirim lewat endpoint ini.
- **Attempt log**: setiap submit tercatat `correct`/`incorrect` tanpa plaintext flag.
- **Refleksi/debrief**: setelah solve atau walkthrough terbuka, peserta dapat mengisi
  jawaban refleksi dan menandai perlu diulang. Review queue berisi challenge yang
  refleksinya belum selesai, yang ditandai `needs_review`, dan yang disarankan diulang
  (solve dengan hint atau walkthrough).
- **Timer & resume**: start/pause/reset tersimpan di server; dashboard menampilkan
  challenge terakhir yang aktif untuk melanjutkan sesi.
- **Daily plan & skill map**: diturunkan dari 30 manifest (day 1..30, domain, skill) dan
  progress pengguna; tidak ada data hard-code terpisah yang bisa drift.
