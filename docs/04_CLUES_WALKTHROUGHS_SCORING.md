# 04 — Clue, Walkthrough, Refleksi, dan Scoring

## 1. Prinsip

1. Clue membantu peserta **berpikir**, bukan menggantikan proses berpikir.
2. Walkthrough adalah konten solusi teknis lengkap dan **hanya terbuka lewat aksi
   menyerah yang eksplisit**, terpisah dari tombol hint.
3. Skor tidak pernah dihitung atau dikirim ke klien sebagai sumber kebenaran; server
   menyimpan state dan menghitung ulang setiap respons.
4. Belajar tetap tercatat meski peserta memakai hint atau menyerah.

## 2. Hint berjenjang

- Setiap challenge memiliki minimal **3 hint** dengan level berurutan 1..N.
- Biaya hint mengikuti tingkat kesulitan dan level:

| Difficulty | Base points | Biaya hint level 1 / 2 / 3 |
| --- | --- | --- |
| easy | 100 | 10 / 15 / 20 |
| medium | 200 | 20 / 30 / 40 |
| hard | 300 | 30 / 45 / 60 |

- Peserta hanya dapat membuka hint level `n+1` setelah level `n` terbuka; lompatan
  level menghasilkan `409`, level tidak ada `404`.
- Membuka ulang hint yang sama bersifat idempoten (`already_unlocked: true`) dan tidak
  menambah biaya.
- Isi hint terkunci **tidak dikirim** dalam respons detail challenge. Respons hanya
  memuat hint yang sudah terbuka dan `next_hint: {level, cost}`.
- Hint ke-1 bersifat mengarahkan perhatian; hint ke-2 menyebut keluarga teknik atau
  hipotesis yang bisa diuji; hint ke-3 menunjukkan area pemeriksaan/verifikasi. Tidak ada
  payload final atau flag di dalam hint; walkthrough memuat langkah teknis lengkap.
- Biaya hint diakumulasikan di `progress.hints_cost` dan mengurangi `score` saat flag
  benar diverifikasi (`score = max(0, base_points - hints_cost)`).

## 3. Verifikasi flag

- Endpoint `POST /api/challenges/{cid}/submit` menerima `{flag}` (1–256 karakter,
  di-trim).
- Server menghitung digest `HMAC_SHA256(secret, "verify:<cid>:<flag>")` dan
  membandingkannya dengan digest di vault memakai `hmac.compare_digest` (constant-time).
- Flag plaintext tidak pernah disimpan di database, log attempt, respons API, ataupun
  berkas publik. `attempt_log` hanya mencatat `correct` dan waktu.
- Jawaban salah menambah `wrong_attempts` dan `total_attempts`; jawaban benar
  menandai `solved_at`, status `solved`, dan menghitung skor final.

## 4. Surrender eksplisit dan walkthrough

- Aksi menyerah: `POST /api/challenges/{cid}/surrender` dengan body `{confirm: true}`.
  Body kosong/`false`/string ditolak `400`/`422`.
- Saat surrender: `surrendered_at` dan `walkthrough_unlocked_at` diisi, `lab_events`
  mencatat `surrender`, dan walkthrough menjadi tersedia lewat
  `GET /api/challenges/{cid}/walkthrough`.
- Sebelum surrender, endpoint walkthrough selalu `403` — bahkan bila challenge sudah
  di-solve.
- Effek pada status & skor:
  - Menyerah **sebelum** solve: status menjadi `walkthrough_open`, skor challenge
    menjadi `0`. Jika kemudian peserta menemukan flag dan submit, status berubah menjadi
    `solved` tetapi skor tetap `0` (tidak ada skor untuk solve setelah menyerah).
  - Menyerah **setelah** solve: status tetap `solved` dan skor yang sudah diperoleh tetap.
  - Membuka hint setelah solve atau setelah surrender tidak mengurangi skor yang sudah
    diperoleh.

## 5. Matriks state & gating

| Kejadian | Status | Skor | Debrief | Walkthrough | Refleksi |
| --- | --- | --- | --- | --- | --- |
| Belum mulai | `not_started` | 0 | tertutup | tertutup | ditolak 403 |
| Aktivitas pertama (buka hint/lab/notes/timer) | `in_progress` | potensi | tertutup | tertutup | ditolak 403 |
| Submit benar (tanpa surrender) | `solved` | `base − hints_cost` | terbuka | tetap tertutup | diterima |
| Surrender dulu | `walkthrough_open` | 0 | terbuka | terbuka | diterima |
| Surrender lalu submit benar | `solved` | tetap 0 | terbuka | terbuka | diterima |
| Solve lalu surrender | `solved` | tetap | terbuka | terbuka | diterima |

`max_possible_score` dihitung `base_points − hints_cost` bila belum menyerah, dan 0
setelah menyerah.

## 6. Debrief dan refleksi

- Debrief (`debrief_md`, `mitigations`, `reflection_questions`) terkunci sebelum
  challenge selesai (solve atau surrender). Sebelum itu API mengembalikan `null`/`[]`.
- `POST /api/challenges/{cid}/reflection` menolak `403` bila debrief belum terbuka.
- Body refleksi: `answers` (maks 10 string), `needs_review` (opsional), `mark_reviewed`
  (opsional).
- Menyimpan refleksi mengisi `reflection_completed_at`. `needs_review: true` menandai
  peserta ingin mengulang; `mark_reviewed: true` mengisi `reviewed_at`.
- Perubahan `needs_review` setelah refleksi tersimpan dimungkinkan lewat body berisi
  `needs_review` saja.

## 7. Review queue

`GET /api/review` mengembalikan item untuk challenge berstatus `solved` atau
`walkthrough_open` yang memenuhi salah satu alasan:

| Alasan | Kondisi |
| --- | --- |
| `reflection_pending` | `reflection_completed_at` masih kosong |
| `flagged_for_review` | `needs_review = 1` |
| `retry_recommended` | ada biaya hint > 0 atau pernah menyerah, dan `reviewed_at` kosong |

Frontend menampilkan alasan, refleksi, dan tombol **Tandai sudah ditinjau** yang
mengisi `reviewed_at` (hanya item tersebut yang hilang dari antrean).

## 8. Timer, catatan, dan lab reset

- Timer dikelola server: `start`, `pause`, `reset` lewat `POST .../timer`. Timer
  mengakumulasi detik; `reset` hanya mereset timer (dan menyimpan akumulasi 0), tidak
  menghapus progress, hint, atau skor.
- Catatan disimpan di `notes` (maks 20.000 karakter) via `PUT .../notes`; kosong
  diperbolehkan.
- Reset lab (`POST .../lab/reset` dengan `{confirm: true}`) menghapus workspace dan
  menyalakan ulang lab; state belajar di SQLite tidak berubah.

## 9. Skor total, dashboard, rencana, skill

- Total skor = jumlah `progress.score` seluruh challenge (maks 4.800).
- Dashboard: ringkasan total (selesai, sedang berjalan, walkthrough terbuka, skor,
  persentase), challenge aktif/berikutnya, antrean review, aktivitas terakhir.
- Rencana 30 hari: hari dikelompokkan per minggu `ceil(day/7)` (Minggu 1: hari 1–7,
  Minggu 2: 8–14, Minggu 3: 15–21, Minggu 4: 22–28, Minggu 5: 29–30).
- Peta skill: agregasi per domain dan per skill dari 30 manifest.

## 10. Mengapa hint dan walkthrough tidak bocor

- Detail challenge mengambil daftar hint hanya dari tabel `hint_unlocks`; walkthrough
  hanya bila `walkthrough_unlocked_at` terisi; debrief hanya bila `solved` atau
  `surrendered`.
- Manifest dan registry internal tidak pernah diserialisasi langsung ke API.
- Test keamanan memindai seluruh payload API publik terhadap flag nyata, digest vault,
  secret, dan potongan awal walkthrough; test frontend memindai bundle `dist/assets`.
