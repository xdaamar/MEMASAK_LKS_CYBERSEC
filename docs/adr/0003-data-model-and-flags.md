# ADR-0003: Data Model, Flag Vault, dan Verifikasi

- Status: Accepted
- Tanggal: 2026-12-15

## Keputusan

### Flag

- Secret server-side 256-bit: env `LKS_FLAG_SECRET` atau file `data/flag_secret.key`
  (mode 0600, dibuat otomatis).
- Flag challenge diturunkan deterministik: `LKS{<HMAC-SHA256(secret, "flag:<id>")[:24]>}`,
  sehingga build ulang dengan secret sama menghasilkan artefak & flag sama.
- Vault `data/flags.json` hanya menyimpan digest
  `HMAC-SHA256(secret, "verify:<id>:<flag>")` per challenge — **bukan plaintext flag**.
- Verifikasi: hitung digest dari input, bandingkan dengan `hmac.compare_digest` (constant
  time). Input dibatasi panjangnya; tidak ada pencatatan plaintext flag.
- Manifest challenge tidak memuat flag; API publik tidak pernah mengirim flag, digest,
  walkthrough terkunci, hint terkunci, atau isi file privat layanan.

### Skema SQLite (migrasi `backend/app/migrations/`)

- `progress` — status per challenge (`not_started`, `in_progress`, `solved`,
  `walkthrough_open`), timestamp mulai/selesai/surrender, timer akumulatif, jumlah hint
  terbuka + biaya, skor, hitungan attempt, refleksi, flag review.
- `attempt_log` — `(id, challenge_id, submitted_at, correct)` saja; **tidak ada flag**.
- `hint_unlocks` — `(challenge_id, level, unlocked_at)`.
- `notes` — catatan peserta per challenge.
- `reflections` — jawaban refleksi, status review, timestamp.
- `lab_events` — audit start/stop/reset.
- `app_state` — metadata lokal (mis. sesi terakhir).

### Scoring

- Skor dasar per difficulty: easy 100, medium 200, hard 300.
- Biaya hint (dari `HINTS.yaml`): umumnya 10/15/25. Skor saat solve = `max(0,
  base - total_biaya_hint)` bila belum surrender; bila walkthrough sudah dibuka sebelum
  solve, skor solve = 0 (status belajar tetap `solved` setelah flag benar).
- Skor yang sudah diperoleh **tidak dihapus** ketika walkthrough dibuka setelah solve,
  dan hint setelah solve tidak mengurangi skor yang sudah tercatat.
